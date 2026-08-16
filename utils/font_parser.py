import struct

def get_font_name(font_path):
    try:
        with open(font_path, 'rb') as f:
            data = f.read(12)
            num_tables = struct.unpack(">H", data[4:6])[0]
            name_table_offset = None
            for _ in range(num_tables):
                data = f.read(16)
                tag, checksum, offset, length = struct.unpack(">4sLLL", data)
                if tag == b'name':
                    name_table_offset = offset
                    break
            if not name_table_offset: return None
            f.seek(name_table_offset)
            data = f.read(6)
            format_selector, count, string_offset = struct.unpack(">HHH", data)
            string_start = name_table_offset + string_offset
            name = ""
            for _ in range(count):
                data = f.read(12)
                pid, eid, lid, name_id, length, offset = struct.unpack(">HHHHHH", data)
                if name_id == 1:
                    current_pos = f.tell()
                    f.seek(string_start + offset)
                    raw_name = f.read(length)
                    f.seek(current_pos)
                    if pid == 3 and eid == 1:
                        try: return raw_name.decode('utf-16be')
                        except: pass
                    elif pid == 1 and eid == 0:
                        try: return raw_name.decode('mac_roman')
                        except: pass
                    if not name: 
                         try: name = raw_name.decode('utf-8', errors='ignore')
                         except: pass
            return name.strip() if name else None
    except Exception as e:
        print(f"Gagal baca font: {e}")
        return None

