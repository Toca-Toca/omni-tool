import os
import shutil
import tkinter as tk
from tkinter import messagebox, font, filedialog, colorchooser, ttk
import math
import psutil
import platform
import subprocess
import getpass
import ctypes
import socket
import json
import struct
from datetime import datetime

from tkinter import messagebox, font, filedialog, colorchooser, ttk
from utils.config import APP_CONFIG, THEME, UI_FONT, UI_FONT_BOLD, LIST_FONT, format_size, save_config_file, DEFAULT_TERM
from utils.font_parser import get_font_name
from gui.gauge import AnalogGauge

    def __init__(self, root):
        self.root = root
        self.root.title("File Manager - Omni v25")
        self.root.geometry("950x850") 
        self.root.configure(bg=THEME["bg_primary"])

        self.show_hidden = APP_CONFIG["show_hidden_startup"]
        
        start_path = APP_CONFIG["last_path"]
        if not os.path.exists(start_path): start_path = os.getcwd()
        self.current_path = start_path
        
        self.sort_by = 'name' 
        self.sort_reverse = False
        self.list_data = [] 
        self.clipboard_source = None
        self.clipboard_mode = None
        self.last_listbox_width = 0
        self._window_states = {} 

        # === MONITOR FRAME ===
        monitor_frame = tk.Frame(root, bg=THEME["bg_primary"], pady=10)
        monitor_frame.pack(fill="x")
        container_gauge = tk.Frame(monitor_frame, bg=THEME["bg_primary"])
        container_gauge.pack(anchor="center")
        self.ram_gauge = AnalogGauge(container_gauge, title="RAM USAGE", line_color=THEME["fg_green"])
        self.ram_gauge.pack(side=tk.LEFT, padx=20)
        self.disk_gauge = AnalogGauge(container_gauge, title="STORAGE", line_color=THEME["fg_warn"])
        self.disk_gauge.pack(side=tk.LEFT, padx=20)

        # === STATUS BAR ===
        self.info_frame = tk.Frame(root, bg=THEME["bg_secondary"], pady=5, padx=10)
        self.info_frame.pack(fill="x", pady=(0, 10))
        self.info_center_container = tk.Frame(self.info_frame, bg=THEME["bg_secondary"])
        self.info_center_container.pack(expand=True)

        def mk_stat_lbl(parent, txt, fg): return tk.Label(parent, text=txt, bg=THEME["bg_secondary"], fg=fg, font=UI_FONT)
        self.lbl_user = mk_stat_lbl(self.info_center_container, "User", "#f9e2af")
        self.lbl_user.pack(side=tk.LEFT, padx=15)
        tk.Label(self.info_center_container, text="|", bg=THEME["bg_secondary"], fg="#585b70").pack(side=tk.LEFT)
        self.lbl_items = mk_stat_lbl(self.info_center_container, "Items: 0", THEME["fg_accent"])
        self.lbl_items.pack(side=tk.LEFT, padx=15)
        tk.Label(self.info_center_container, text="|", bg=THEME["bg_secondary"], fg="#585b70").pack(side=tk.LEFT)
        self.lbl_size = mk_stat_lbl(self.info_center_container, "Size: 0 B", THEME["fg_green"])
        self.lbl_size.pack(side=tk.LEFT, padx=15)
        tk.Label(self.info_center_container, text="|", bg=THEME["bg_secondary"], fg="#585b70").pack(side=tk.LEFT)
        self.lbl_free = mk_stat_lbl(self.info_center_container, "Free: 0 GB", THEME["fg_danger"])
        self.lbl_free.pack(side=tk.LEFT, padx=15)

        # === WORK AREA ===
        fm_frame = tk.Frame(root, bg=THEME["bg_primary"], padx=20, pady=5)
        fm_frame.pack(fill="both", expand=True)

        self.nav_frame = tk.Frame(fm_frame, bg=THEME["bg_primary"])
        self.nav_frame.pack(fill="x", pady=(0, 5))
        tk.Label(self.nav_frame, text="PATH:", bg=THEME["bg_primary"], fg=THEME["fg_accent"], font=UI_FONT_BOLD).pack(side=tk.LEFT)
        self.path_entry = tk.Entry(self.nav_frame, bg=THEME["bg_secondary"], fg=THEME["fg_primary"], font=UI_FONT, insertbackground="white", relief="flat")
        self.path_entry.pack(side=tk.LEFT, fill="x", expand=True, padx=10)
        self.path_entry.bind('<Return>', self.on_enter_pressed)
        self.path_entry.bind('<KeyRelease>', self.on_key_release)
        self.path_entry.bind('<Tab>', self.on_tab_pressed)
        self._tab_matches = []; self._tab_index = 0
        
        tk.Button(self.nav_frame, text="Go", command=self.on_enter_pressed, bg=THEME["fg_accent"], fg="#1e1e2e", font=UI_FONT_BOLD).pack(side=tk.LEFT)
        tk.Button(self.nav_frame, text="⋮", command=self.open_options_menu, bg=THEME["bg_secondary"], fg=THEME["fg_primary"], font=UI_FONT_BOLD, width=3).pack(side=tk.LEFT, padx=(5,0))

        self.clipboard_frame = tk.Frame(fm_frame, bg=THEME["bg_primary"], height=0) 

        self.listbox = tk.Listbox(fm_frame, selectmode=tk.EXTENDED, bg="#181825", fg=THEME["fg_primary"], selectbackground=THEME["selection"], 
                                  font=LIST_FONT, borderwidth=0, highlightthickness=0)
        self.listbox.pack(side=tk.LEFT, fill="both", expand=True)
        self.listbox.bind("<MouseWheel>", self.on_mouse_wheel)
        self.listbox.bind("<Button-4>", self.on_mouse_wheel)
        self.listbox.bind("<Button-5>", self.on_mouse_wheel)
        self.listbox.bind('<Double-1>', self.on_double_click_action)
        self.listbox.bind('<<ListboxSelect>>', self.on_item_selected)
        self.listbox.bind('<Configure>', self.on_listbox_resize)
        self.listbox.bind('<Left>', lambda e: self.go_back())
        self.listbox.bind('<Right>', self.on_right_arrow_action)

        # === NAVIGASI ===
        btn_frame = tk.Frame(root, bg=THEME["bg_secondary"], pady=10, padx=10)
        btn_frame.pack(fill="x", side=tk.BOTTOM)
        def add_btn(text, cmd, color, icon=""):
            btn = tk.Button(btn_frame, text=f"{icon} {text}", command=cmd, bg=color, fg="#1e1e2e", 
                            font=UI_FONT_BOLD, relief="flat", activebackground=color, cursor="hand2")
            btn.pack(side=tk.LEFT, fill="x", expand=True, padx=4)
        add_btn("Up", self.go_back, THEME["fg_accent"], "⬆")
        add_btn("Term", self.open_terminal_here, THEME["fg_warn"], "💻")
        add_btn("Edit", self.edit_file_internal, "#f9e2af", "📝")
        add_btn("Del", self.delete_file, THEME["fg_danger"], "🗑")

        self.root.bind('<Control-h>', lambda e: self.toggle_hidden())
        self.root.bind('<Control-t>', lambda e: self.open_terminal_here())
        self.root.bind('<Delete>', lambda e: self.delete_file())
        self.root.bind('<F5>', lambda e: self.change_directory(self.current_path))

        self.update_stats()
        self.change_directory(self.current_path)
        try: self.lbl_user.config(text=f"👤 {getpass.getuser()} @ {platform.system()}")
        except: pass

    def on_right_arrow_action(self, event):
        path, is_dir = self.get_selected_path()
        if path and is_dir: self.change_directory(path)

    def _check_lock(self, win_id):
        if self._window_states.get(win_id, False): return False
        self._window_states[win_id] = True
        return True
    def _release_lock(self, win, win_id):
        def _on_close(): self._window_states[win_id] = False; win.destroy()
        win.protocol("WM_DELETE_WINDOW", _on_close)

    # --- SYSTEM INFO ---
    def show_system_info(self):
        if not self._check_lock('sys_info'): return
        info_win = tk.Toplevel(self.root); self._release_lock(info_win, 'sys_info')
        info_win.title("Fastfetch Info"); info_win.geometry("550x600"); info_win.configure(bg=THEME["bg_primary"])
        tk.Label(info_win, text="SYSTEM INFORMATION", bg=THEME["bg_primary"], fg=THEME["fg_accent"], font=("Consolas", 14, "bold")).pack(pady=(20, 5))
        tk.Label(info_win, text=f"{getpass.getuser()}@{platform.node()}", bg=THEME["bg_primary"], fg=THEME["fg_green"], font=(NAMA_FONT, 12, "bold")).pack()
        tk.Frame(info_win, height=2, bg=THEME["selection"], width=400).pack(pady=10)
        data_frame = tk.Frame(info_win, bg=THEME["bg_primary"], padx=30); data_frame.pack(fill="both", expand=True)
        def add_row(key, val, color=THEME["fg_primary"]):
            row = tk.Frame(data_frame, bg=THEME["bg_primary"], pady=2); row.pack(fill="x")
            tk.Label(row, text=key, bg=THEME["bg_primary"], fg=color, font=UI_FONT_BOLD, width=15, anchor="w").pack(side=tk.LEFT)
            tk.Label(row, text=":", bg=THEME["bg_primary"], fg="#585b70", font=UI_FONT_BOLD, width=2).pack(side=tk.LEFT)
            tk.Label(row, text=val, bg=THEME["bg_primary"], fg=THEME["fg_primary"], font=UI_FONT, anchor="w", wraplength=350, justify="left").pack(side=tk.LEFT, fill="x")
        try:
            uname = platform.uname(); mem = psutil.virtual_memory(); swap = psutil.swap_memory()
            cpu_freq = psutil.cpu_freq(); cpu_count = psutil.cpu_count(logical=True)
            boot_time = datetime.fromtimestamp(psutil.boot_time()); uptime = datetime.now() - boot_time; uptime_str = str(uptime).split('.')[0] 
            disk = psutil.disk_usage('/')
            try: s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.connect(("8.8.8.8", 80)); local_ip = s.getsockname()[0]; s.close()
            except: local_ip = "127.0.0.1"
            shell = os.environ.get('COMSPEC') if IS_WINDOWS else os.environ.get('SHELL')
            shell = os.path.basename(shell) if shell else "Unknown"
            screen = f"{self.root.winfo_screenwidth()}x{self.root.winfo_screenheight()}"
            add_row("OS", f"{uname.system} {uname.release}", THEME["fg_danger"]); add_row("Kernel", uname.version, THEME["fg_danger"])
            add_row("Uptime", uptime_str, THEME["fg_warn"]); add_row("Shell", shell, "#f9e2af"); add_row("Resolution", screen, THEME["fg_green"])
            tk.Frame(data_frame, height=5, bg=THEME["bg_primary"]).pack() 
            add_row("CPU", f"{uname.processor} ({cpu_count})", THEME["fg_accent"])
            if cpu_freq: add_row("Frequency", f"{cpu_freq.current:.2f} MHz", THEME["fg_accent"])
            add_row("Memory", f"{format_size(mem.used)} / {format_size(mem.total)} ({mem.percent}%)", "#cba6f7")
            add_row("Swap", f"{format_size(swap.used)} / {format_size(swap.total)}", "#cba6f7")
            add_row("Disk (C:/)", f"{format_size(disk.used)} / {format_size(disk.total)} ({disk.percent}%)", "#f5c2e7")
            tk.Frame(data_frame, height=5, bg=THEME["bg_primary"]).pack() 
            add_row("Local IP", local_ip, "#94e2d5"); add_row("Hostname", socket.gethostname(), "#94e2d5")
            battery = psutil.sensors_battery()
            if battery: status = "Charging" if battery.power_plugged else "Discharging"; add_row("Battery", f"{battery.percent}% [{status}]", "#a6adc8")
        except Exception as e: tk.Label(data_frame, text=f"Error: {e}", fg="red", bg=THEME["bg_primary"]).pack()

    # --- SETTINGS WINDOW ---
    def open_settings_window(self):
        if not self._check_lock('settings_win'): return
        sw = tk.Toplevel(self.root); self._release_lock(sw, 'settings_win')
        sw.title("Settings"); sw.geometry("450x550"); sw.configure(bg=THEME["bg_primary"])
        tk.Label(sw, text="⚙ SETTINGS", bg=THEME["bg_primary"], fg=THEME["fg_accent"], font=(NAMA_FONT, 14, "bold")).pack(pady=15)
        
        tab_control = ttk.Notebook(sw)
        tab_tampilan = tk.Frame(tab_control, bg=THEME["bg_primary"]); tab_umum = tk.Frame(tab_control, bg=THEME["bg_primary"])
        tab_control.add(tab_tampilan, text="Tampilan & Font"); tab_control.add(tab_umum, text="Umum")
        tab_control.pack(expand=1, fill="both", padx=10, pady=5)

        # -- TAB TAMPILAN --
        f_font = tk.LabelFrame(tab_tampilan, text="Font Settings", bg=THEME["bg_primary"], fg=THEME["fg_primary"], padx=10, pady=10)
        f_font.pack(fill="x", padx=10, pady=10)
        
        tk.Label(f_font, text="Font Path (.ttf):", bg=THEME["bg_primary"], fg="#a6adc8").pack(anchor="w")
        ent_font_path = tk.Entry(f_font, bg=THEME["bg_secondary"], fg="white"); ent_font_path.pack(fill="x", pady=5)
        ent_font_path.insert(0, APP_CONFIG.get("font_path", ""))

        # Storage tersembunyi untuk nama font
        font_name_storage = [APP_CONFIG.get("font_name", "")]
        
        def browse_font():
            f = filedialog.askopenfilename(filetypes=[("TrueType Font", "*.ttf")])
            if f:
                ent_font_path.delete(0, tk.END); ent_font_path.insert(0, f)
                detected_name = get_font_name(f)
                if detected_name:
                    font_name_storage[0] = detected_name 
                else: messagebox.showwarning("Warning", "Gagal membaca nama font otomatis.\nPastikan font valid.")
        tk.Button(f_font, text="Browse...", command=browse_font, bg=THEME["bg_secondary"], fg="white").pack(anchor="e")

        f_color = tk.LabelFrame(tab_tampilan, text="Color Theme", bg=THEME["bg_primary"], fg=THEME["fg_primary"], padx=10, pady=10)
        f_color.pack(fill="x", padx=10)
        temp_colors = APP_CONFIG["theme"].copy()
        def pick_color(key, btn_ref):
            c = colorchooser.askcolor(title=f"Pilih Warna {key}", color=temp_colors[key])[1]
            if c: temp_colors[key] = c; btn_ref.config(bg=c)
        def mk_col_btn(lbl, key):
            r = tk.Frame(f_color, bg=THEME["bg_primary"]); r.pack(fill="x", pady=2)
            tk.Label(r, text=lbl, bg=THEME["bg_primary"], fg="#cdd6f4", width=15, anchor="w").pack(side=tk.LEFT)
            b = tk.Button(r, text="   ", bg=temp_colors[key], width=5); b.config(command=lambda: pick_color(key, b)); b.pack(side=tk.RIGHT)
        mk_col_btn("Background Utama", "bg_primary"); mk_col_btn("Background Panel", "bg_secondary")
        mk_col_btn("Teks Utama", "fg_primary"); mk_col_btn("Aksen Warna", "fg_accent"); mk_col_btn("Warna Seleksi", "selection")

        # -- TAB UMUM --
        chk_hidden_var = tk.BooleanVar(value=APP_CONFIG.get("show_hidden_startup", False))
        tk.Checkbutton(tab_umum, text="Tampilkan Hidden Files saat Startup", variable=chk_hidden_var, 
                       bg=THEME["bg_primary"], fg=THEME["fg_primary"], selectcolor=THEME["bg_secondary"]).pack(pady=10, anchor="w", padx=20)
        
        tk.Label(tab_umum, text="Default Terminal:", bg=THEME["bg_primary"], fg="#cdd6f4").pack(anchor="w", padx=20, pady=(10,0))
        
        # Opsi Terminal Dynamic Sesuai OS
        if IS_WINDOWS:
            term_opts = ["cmd", "powershell"]
        else:
            term_opts = ["x-terminal-emulator", "gnome-terminal", "konsole", "kitty", "alacritty", "xfce4-terminal"]
            
        term_combo = ttk.Combobox(tab_umum, values=term_opts); term_combo.pack(fill="x", padx=20)
        term_combo.set(APP_CONFIG.get("terminal_cmd", DEFAULT_TERM))

        def save_settings():
            APP_CONFIG["font_path"] = ent_font_path.get()
            APP_CONFIG["font_name"] = font_name_storage[0]
            APP_CONFIG["theme"] = temp_colors
            APP_CONFIG["show_hidden_startup"] = chk_hidden_var.get()
            APP_CONFIG["terminal_cmd"] = term_combo.get()
            save_config_file(APP_CONFIG)
            messagebox.showinfo("Saved", "Settings saved!\nPlease RESTART the application to apply the changes.")
            sw.destroy(); self._window_states['settings_win'] = False
        tk.Button(sw, text="💾 SAVE", command=save_settings, bg=THEME["fg_green"], fg="#1e1e2e", font=UI_FONT_BOLD).pack(side=tk.BOTTOM, fill="x", pady=10, padx=10)

    # --- MENU OPERATIONS ---
    def open_options_menu(self):
        if not self._check_lock('menu_opsi'): return 
        menu = tk.Toplevel(self.root); self._release_lock(menu, 'menu_opsi')
        menu.title("Options"); menu.geometry("250x480"); menu.configure(bg=THEME["bg_primary"])
        tk.Label(menu, text="OPERATIONS:", bg=THEME["bg_primary"], fg=THEME["fg_green"], font=UI_FONT_BOLD).pack(pady=(10,5))
        def go_to_create(): self._window_states['menu_opsi'] = False; menu.destroy(); self.show_create_popup()
        tk.Button(menu, text="➕ Create New...", command=go_to_create, bg=THEME["fg_green"], fg="#1e1e2e", font=UI_FONT, anchor="w", padx=20).pack(fill="x", pady=2, padx=10)
        def go_to_sys(): self._window_states['menu_opsi'] = False; menu.destroy(); self.show_system_info()
        tk.Button(menu, text="💻 About System", command=go_to_sys, bg=THEME["fg_accent"], fg="#1e1e2e", font=UI_FONT, anchor="w", padx=20).pack(fill="x", pady=2, padx=10)
        def go_to_settings(): self._window_states['menu_opsi'] = False; menu.destroy(); self.open_settings_window()
        tk.Button(menu, text="⚙ Settings...", command=go_to_settings, bg="#f9e2af", fg="#1e1e2e", font=UI_FONT, anchor="w", padx=20).pack(fill="x", pady=2, padx=10)
        tk.Frame(menu, height=2, bg=THEME["bg_secondary"]).pack(fill="x", padx=10, pady=10) 
        tk.Label(menu, text="SORTING:", bg=THEME["bg_primary"], fg=THEME["fg_accent"], font=UI_FONT_BOLD).pack(pady=5)
        def mk_sort_btn(txt, val, rev):
            color = THEME["fg_accent"] if self.sort_by == val and self.sort_reverse == rev else THEME["bg_secondary"]
            fg = "#1e1e2e" if self.sort_by == val and self.sort_reverse == rev else THEME["fg_primary"]
            cmd = lambda: self.apply_sort(val, rev, menu)
            tk.Button(menu, text=txt, command=cmd, bg=color, fg=fg, font=UI_FONT, anchor="w", padx=20).pack(fill="x", pady=2, padx=10)
        mk_sort_btn("📄 Nama (A-Z)", "name", False); mk_sort_btn("📄 Nama (Z-A)", "name", True)
        mk_sort_btn("📅 Tanggal (Baru)", "date", True); mk_sort_btn("📅 Tanggal (Lama)", "date", False)
        mk_sort_btn("📊 Ukuran (0-9)", "size", False); mk_sort_btn("📊 Ukuran (9-0)", "size", True)

    def apply_sort(self, by, rev, window):
        self.sort_by = by; self.sort_reverse = rev; self.refresh_listbox_content(self.current_path)
        self._window_states['menu_opsi'] = False; window.destroy()

    def show_create_popup(self):
        if not self._check_lock('create_popup'): return
        cw = tk.Toplevel(self.root); self._release_lock(cw, 'create_popup')
        cw.title("Create New"); cw.geometry("400x180"); cw.configure(bg=THEME["bg_primary"])
        tk.Label(cw, text="CREATE NEW ITEM", bg=THEME["bg_primary"], fg=THEME["fg_green"], font=(NAMA_FONT, 12, "bold")).pack(pady=10)
        entry_name = tk.Entry(cw, bg=THEME["bg_secondary"], fg="white", font=UI_FONT, justify="center"); entry_name.pack(fill="x", padx=30, pady=10); entry_name.focus_set()
        def do_create(event=None):
            name = entry_name.get().strip()
            if not name: return
            full_path = os.path.join(self.current_path, name)
            if os.path.exists(full_path): messagebox.showerror("Error", "Nama sudah ada!"); return
            try:
                if "." in name: open(full_path, 'w').close()
                else: os.mkdir(full_path)
                self._window_states['create_popup'] = False; cw.destroy(); self.refresh_listbox_content(self.current_path)
            except Exception as e: messagebox.showerror("Gagal", f"Error: {e}")
        tk.Button(cw, text="CREATE", command=do_create, bg=THEME["fg_green"], fg="#1e1e2e", font=UI_FONT_BOLD).pack(pady=5); cw.bind('<Return>', do_create)

    # --- CORE ---
    def get_smart_time(self, timestamp):
        dt = datetime.fromtimestamp(timestamp); now = datetime.now()
        if (now - dt).total_seconds() > 86400: return dt.strftime("[%Y-%m-%d]")
        else: return dt.strftime("[%H:%M]")

    def fit_text_custom(self, prefix, name, suffix, max_width, font_obj):
        prefix_w = font_obj.measure(prefix); suffix_w = font_obj.measure(suffix); name_w = font_obj.measure(name)
        spacing = 20; total_needed = prefix_w + name_w + suffix_w + spacing
        if total_needed <= max_width: return f"{prefix}  {name}  {suffix}"
        available_for_name = max_width - prefix_w - suffix_w - spacing
        if available_for_name < 20: available_for_name = 20 
        ellipsis_w = font_obj.measure("..."); target = available_for_name - ellipsis_w
        trunc_name = name
        for i in range(len(name), 0, -1):
            if font_obj.measure(name[:i]) <= target: trunc_name = name[:i] + "..."; break
        return f"{prefix}  {trunc_name}  {suffix}"

    def on_listbox_resize(self, event):
        if abs(event.width - self.last_listbox_width) > 5:
            self.last_listbox_width = event.width; self.refresh_listbox_content(self.current_path)

    def change_directory(self, new_path):
        if os.path.isdir(new_path):
            self.current_path = new_path
            self.path_entry.delete(0, tk.END); self.path_entry.insert(0, self.current_path)
            self.refresh_listbox_content(self.current_path); self.update_dir_info(self.current_path)
            if self.clipboard_mode is None: self.clear_clipboard_frame()
            APP_CONFIG["last_path"] = self.current_path
            save_config_file(APP_CONFIG)
        else: messagebox.showwarning("Error", "Folder tidak ditemukan!")

    def refresh_listbox_content(self, directory, filter_text=""):
        self.listbox.delete(0, tk.END); self.list_data = [] 
        try:
            items = os.listdir(directory)
            if not self.show_hidden: items = [i for i in items if not i.startswith('.')]
            if filter_text: items = [i for i in items if i.lower().startswith(filter_text.lower())]
            folders = []; files = []
            for item in items:
                full_path = os.path.join(directory, item)
                try: stats = os.stat(full_path); item_data = {'name': item, 'path': full_path, 'time': stats.st_ctime, 'size': stats.st_size, 'is_dir': os.path.isdir(full_path)}
                except: item_data = {'name': item, 'path': full_path, 'time': 0, 'size': 0, 'is_dir': os.path.isdir(full_path)}
                if item_data['is_dir']: folders.append(item_data)
                else: files.append(item_data)
            def get_sort_key(x):
                if self.sort_by == 'name': return x['name'].lower()
                elif self.sort_by == 'date': return x['time']
                elif self.sort_by == 'size': return x['size']
            folders.sort(key=get_sort_key, reverse=self.sort_reverse); files.sort(key=get_sort_key, reverse=self.sort_reverse)
            list_font = font.Font(font=LIST_FONT); available_width = self.listbox.winfo_width() - 25
            if available_width < 50: available_width = 500
            def add_to_list(data_list):
                for item in data_list:
                    time_str = self.get_smart_time(item['time']); size_str = "[DIR]" if item['is_dir'] else f"[{format_size(item['size'])}]"
                    display_text = self.fit_text_custom(time_str, size_str, item['name'], available_width, list_font)
                    self.list_data.append(item); self.listbox.insert(tk.END, display_text)
                    if item['is_dir']: self.listbox.itemconfig(tk.END, {'fg': THEME["fg_accent"]})
            add_to_list(folders); add_to_list(files)
        except Exception as e: messagebox.showerror("Akses Ditolak", f"Tidak bisa membuka folder:\n{e}")

    def get_selected_paths(self):
        sels = self.listbox.curselection(); results = []
        for idx in sels:
            if idx < len(self.list_data): results.append((self.list_data[idx]['path'], self.list_data[idx]['is_dir']))
        return results

    def get_selected_path(self):
        sel = self.listbox.curselection()
        if not sel: return None, None
        idx = sel[0]
        if idx < len(self.list_data): return self.list_data[idx]['path'], self.list_data[idx]['is_dir']
        return None, None

    def on_item_selected(self, event):
        path, is_dir = self.get_selected_path()
        if path: self.path_entry.delete(0, tk.END); self.path_entry.insert(0, path)
        if self.clipboard_source is not None: return
        sels = self.get_selected_paths()
        if not sels: self.clear_clipboard_frame(); return
        self.clear_clipboard_frame()
        self.clipboard_frame.pack(fill="x", pady=(0, 5), before=self.listbox)
        self.clipboard_frame.config(bg=THEME["bg_secondary"], pady=5) 
        def mk_btn(txt, cmd, bg_col): tk.Button(self.clipboard_frame, text=txt, command=cmd, bg=bg_col, fg="#1e1e2e", font=("Consolas", 9, "bold"), relief="flat").pack(side=tk.LEFT, padx=10, expand=True, fill="x")
        paths_only = [p[0] for p in sels]
        mk_btn("📋 Copy Path", lambda: self.action_copy_path(paths_only), "#94e2d5")
        mk_btn("📄 Copy", lambda: self.set_clipboard(paths_only, 'copy'), THEME["fg_green"])
        mk_btn("✂ Cut", lambda: self.set_clipboard(paths_only, 'cut'), THEME["fg_danger"])
        if len(sels) == 1: mk_btn("ℹ Info", lambda: self.show_file_properties(sels[0][0]), THEME["fg_accent"])
        else: tk.Label(self.clipboard_frame, text=f"{len(sels)} Items Selected", bg=THEME["bg_secondary"], fg=THEME["fg_primary"], font=UI_FONT_BOLD).pack(side=tk.LEFT, padx=10)

    def clear_clipboard_frame(self):
        for widget in self.clipboard_frame.winfo_children(): widget.destroy()
        self.clipboard_frame.config(height=0, pady=0, bg=THEME["bg_primary"]); self.clipboard_frame.pack_forget()

    def set_clipboard(self, paths, mode):
        self.clipboard_source = paths if isinstance(paths, list) else [paths]
        self.clipboard_mode = mode
        self.clear_clipboard_frame()
        self.clipboard_frame.pack(fill="x", pady=(0, 5), before=self.listbox)
        self.clipboard_frame.config(bg=THEME["fg_warn"], pady=5)
        def mk_btn(txt, cmd, bg_col): tk.Button(self.clipboard_frame, text=txt, command=cmd, bg=bg_col, fg="#1e1e2e", font=UI_FONT_BOLD, relief="flat").pack(side=tk.LEFT, padx=10, expand=True, fill="x")
        lbl = f"[{mode.upper()}: {len(self.clipboard_source)} ITEMS]" if len(self.clipboard_source) > 1 else f"[{mode.upper()}: {os.path.basename(self.clipboard_source[0])}]"
        tk.Label(self.clipboard_frame, text=lbl, bg=THEME["fg_warn"], fg="#1e1e2e", font=UI_FONT_BOLD).pack(side=tk.TOP, fill="x")
        mk_btn("📥 PASTE HERE", self.action_paste, THEME["fg_green"]); mk_btn("❌ CANCEL", self.action_cancel, THEME["fg_danger"])
    
    def show_file_properties(self, path):
        if not self._check_lock('props'): return
        tipe = "Directory" if os.path.isdir(path) else "File"
        try:
            st = os.stat(path); sz = format_size(st.st_size); cr = datetime.fromtimestamp(st.st_ctime).strftime('%Y-%m-%d %H:%M:%S'); md = datetime.fromtimestamp(st.st_mtime).strftime('%Y-%m-%d %H:%M:%S')
            pw = tk.Toplevel(self.root); self._release_lock(pw, 'props')
            pw.title("Props"); pw.geometry("500x400"); pw.configure(bg=THEME["bg_primary"])
            tk.Label(pw, text=f"{tipe.upper()} PROPS", bg=THEME["bg_primary"], fg=THEME["fg_accent"], font=(NAMA_FONT, 14)).pack(pady=10)
            df = tk.Frame(pw, bg=THEME["bg_primary"], padx=20); df.pack(fill="x")
            def ar(l, v):
                r = tk.Frame(df, bg=THEME["bg_primary"], pady=5); r.pack(fill="x")
                tk.Label(r, text=l, bg=THEME["bg_primary"], fg=THEME["fg_primary"], font=UI_FONT_BOLD, width=15, anchor="w").pack(side=tk.LEFT)
                tk.Label(r, text=v, bg=THEME["bg_primary"], fg="#a6adc8", font=UI_FONT, anchor="w").pack(side=tk.LEFT)
            ar("Size:", sz); ar("Created:", cr); ar("Modified:", md)
            tk.Label(df, text="Full Path:", bg=THEME["bg_primary"], fg=THEME["fg_primary"], font=UI_FONT_BOLD).pack(fill="x", pady=(10,0))
            tk.Label(df, text=path, bg=THEME["bg_primary"], fg="#a6adc8", font=UI_FONT, wraplength=450).pack(fill="x")
            tk.Frame(pw, height=2, bg=THEME["bg_secondary"]).pack(fill="x", padx=20, pady=10)
            tk.Label(pw, text="RENAME:", bg=THEME["bg_primary"], fg="#f9e2af", font=UI_FONT_BOLD).pack()
            ren = tk.Entry(pw, bg=THEME["bg_secondary"], fg="white", font=UI_FONT, justify="center"); ren.insert(0, os.path.basename(path)); ren.pack(fill="x", padx=40)
            def sv():
                nn = ren.get(); np = os.path.join(os.path.dirname(path), nn)
                if nn and np != path:
                    try: 
                        os.rename(path, np); messagebox.showinfo("Ok", "Renamed!")
                        self._window_states['props'] = False; pw.destroy()
                        self.refresh_listbox_content(self.current_path); self.clear_clipboard_frame()
                    except Exception as e: messagebox.showerror("Err", str(e))
            tk.Button(pw, text="Save", command=sv, bg=THEME["fg_green"], fg="#1e1e2e", font=UI_FONT_BOLD).pack(pady=10)
        except: self._window_states['props'] = False

    def action_copy_path(self, paths):
        txt = "\n".join(paths) if isinstance(paths, list) else paths
        self.root.clipboard_clear(); self.root.clipboard_append(txt); self.root.update(); messagebox.showinfo("Copied", f"Copied paths")
    def action_cancel(self): self.clipboard_source = None; self.clipboard_mode = None; self.clear_clipboard_frame(); self.on_item_selected(None)
    
    def action_paste(self):
        if not self.clipboard_source: return
        for src in self.clipboard_source:
            dst = os.path.join(self.current_path, os.path.basename(src))
            try:
                if self.clipboard_mode == 'cut': shutil.move(src, dst)
                else: shutil.copytree(src, dst, dirs_exist_ok=True) if os.path.isdir(src) else shutil.copy2(src, dst)
            except Exception as e: messagebox.showerror("Gagal Paste", f"Error pada file:\n{src}\n\n{e}")
        self.action_cancel(); self.refresh_listbox_content(self.current_path); self.update_dir_info(self.current_path)

    # --- EDITOR ---
    def edit_file_internal(self):
        path, is_dir = self.get_selected_path()
        if not path or is_dir: return
        win_id = f"editor_{path}"
        if not self._check_lock(win_id): return
        try:
            with open(path, 'r', encoding='utf-8') as f: content = f.read()
            win = tk.Toplevel(self.root); self._release_lock(win, win_id)
            win.title(f"nano: {os.path.basename(path)}"); win.geometry("800x600"); win.configure(bg=THEME["bg_primary"])
            hf = tk.Frame(win, bg="#cdd6f4", padx=10, pady=2); hf.pack(fill="x")
            tk.Label(hf, text="GNU nano 8.0", bg="#cdd6f4", fg="#1e1e2e", font=UI_FONT_BOLD).pack(side=tk.LEFT)
            lbl_mod = tk.Label(hf, text="", bg="#cdd6f4", fg="#1e1e2e", font=UI_FONT_BOLD); lbl_mod.pack(side=tk.RIGHT)
            tk.Label(hf, text=f"File: {os.path.basename(path)}", bg="#cdd6f4", fg="#1e1e2e", font=UI_FONT_BOLD).pack(side=tk.TOP)
            txt = tk.Text(win, bg=THEME["bg_primary"], fg=THEME["fg_primary"], font=LIST_FONT, insertbackground="white", borderwidth=0, highlightthickness=0, wrap=tk.WORD)
            txt.pack(fill="both", expand=True, padx=5); txt.insert(tk.INSERT, content)
            txt.bind('<KeyPress>', lambda e: lbl_mod.config(text="Modified"))
            sb = tk.Label(win, text=f"[ Read {len(content.splitlines())} lines ]", bg=THEME["bg_primary"], fg=THEME["fg_primary"], font=UI_FONT_BOLD, anchor="w", padx=10); sb.pack(fill="x", pady=(2, 0))
            ff = tk.Frame(win, bg=THEME["bg_primary"], pady=5); ff.pack(fill="x", side=tk.BOTTOM)
            sc = [("^G", "Get Help", "^O", "Write Out", "^W", "Where Is", "^K", "Cut Text"), ("^X", "Exit", "^R", "Read File", "^\\", "Replace", "^U", "Uncut Text")]
            for rd in sc:
                rf = tk.Frame(ff, bg=THEME["bg_primary"]); rf.pack(fill="x", padx=10)
                for i in range(0, len(rd), 2):
                    itf = tk.Frame(rf, bg=THEME["bg_primary"], width=150); itf.pack(side=tk.LEFT, fill="x", expand=True)
                    tk.Label(itf, text=rd[i], bg=THEME["bg_primary"], fg="white", font=UI_FONT_BOLD).pack(side=tk.LEFT)
                    tk.Label(itf, text=f" {rd[i+1]}  ", bg=THEME["bg_primary"], fg="#cdd6f4", font=UI_FONT).pack(side=tk.LEFT)
            def save(e=None):
                try: 
                    with open(path, 'w', encoding='utf-8') as f: f.write(txt.get("1.0", tk.END)[:-1])
                    sb.config(text=f"[ Wrote {len(txt.get('1.0', tk.END).splitlines())} lines ]"); lbl_mod.config(text="")
                except Exception as ex: sb.config(text=str(ex), fg="red")
            def exit_ed(e=None):
                if lbl_mod.cget("text") == "Modified":
                    if not messagebox.askyesno("Save?", "Save changes?"): win.destroy(); return
                    save()
                win.destroy(); self.change_directory(self.current_path)
            win.bind('<Control-o>', save); win.bind('<Control-x>', exit_ed); txt.focus_set()
        except Exception as e: messagebox.showerror("Error", f"Gagal: {e}")

    # --- UTILS LAIN ---
    def update_dir_info(self, d):
        try:
            it = [i for i in os.listdir(d) if self.show_hidden or not i.startswith('.')]
            self.lbl_items.config(text=f"📁 Items: {len(it)}")
            sz = 0
            for i in it:
                p = os.path.join(d, i)
                if os.path.isfile(p):
                    try: sz += os.path.getsize(p)
                    except: pass
            self.lbl_size.config(text=f"📊 View Size: {format_size(sz)}")
        except: pass
    def update_stats(self):
        self.ram_gauge.update_value(psutil.virtual_memory().percent)
        try: du = psutil.disk_usage(self.current_path); self.disk_gauge.update_value(du.percent); self.lbl_free.config(text=f"💾 Free: {format_size(du.free)}")
        except: pass
        self.root.after(2000, self.update_stats)
    def on_enter_pressed(self, e=None): self.change_directory(self.path_entry.get())
    def on_key_release(self, e):
        if e.keysym in ['Return', 'Tab']: return
        t = self.path_entry.get(); b = os.path.dirname(t); k = os.path.basename(t)
        if os.path.isdir(t): self.refresh_listbox_content(t)
        elif os.path.isdir(b): self.refresh_listbox_content(b, filter_text=k)
    def on_tab_pressed(self, e):
        t = self.path_entry.get(); b = os.path.dirname(t); k = os.path.basename(t)
        if not os.path.isdir(b): return "break"
        it = [i for i in os.listdir(b) if i.lower().startswith(k.lower())]
        if not it: return "break"
        if it != self._tab_matches: self._tab_matches = it; self._tab_index = 0
        else: self._tab_index = (self._tab_index + 1) % len(self._tab_matches)
        c = self._tab_matches[self._tab_index]; np = os.path.join(b, c)
        if os.path.isdir(np): np += os.sep
        self.path_entry.delete(0, 'end'); self.path_entry.insert(0, np); self.path_entry.icursor('end'); self.refresh_listbox_content(b, filter_text=c)
        return "break"
    def on_double_click_action(self, e):
        p, d = self.get_selected_path()
        if p: self.change_directory(p) if d else os.startfile(p) if IS_WINDOWS else subprocess.call(['xdg-open', p])
    def go_back(self): self.change_directory(os.path.dirname(self.current_path))
    def open_terminal_here(self):
        term_cmd = APP_CONFIG.get("terminal_cmd", DEFAULT_TERM)
        if IS_WINDOWS:
            subprocess.Popen(f'start {term_cmd} /k "cd /d {self.current_path}"', shell=True)
        else:
            # Linux Logic: Attempt to open terminal emulator
            # Fallback if config is "cmd" (from windows config file)
            if term_cmd in ["cmd", "powershell"]: term_cmd = DEFAULT_TERM
            try:
                subprocess.Popen(term_cmd, cwd=self.current_path, shell=True)
            except Exception as e:
                messagebox.showerror("Error", f"Gagal buka terminal ({term_cmd}):\n{e}")

    def delete_file(self):
        items = self.get_selected_paths()
        if not items: return
        if not messagebox.askyesno("Del?", f"Hapus {len(items)} item?"): return
        for p, d in items:
            try: shutil.rmtree(p) if d else os.remove(p)
            except: pass
        self.change_directory(self.current_path)
    def toggle_hidden(self): self.show_hidden = not self.show_hidden; self.change_directory(self.current_path)
    def on_mouse_wheel(self, event): self.listbox.yview_scroll(int(-1*(event.delta/120)), "units")

