import os
import json
import platform
import ctypes

IS_WINDOWS = platform.system() == "Windows"

# --- CUSTOM CONFIG PATH ---
# Ganti string di bawah ini kalau mau path manual, misal: "D:/Data/OmniConfig"
# Kalau None, dia bakal otomatis cari folder standard OS.
CUSTOM_PATH_DIR = None 

if CUSTOM_PATH_DIR:
    CONFIG_DIR = CUSTOM_PATH_DIR
else:
    # Otomatis deteksi OS untuk lokasi Config yang rapi
    if IS_WINDOWS:
        # Windows: C:\Users\NamaUser\AppData\Roaming\OmniFM
        CONFIG_DIR = os.path.join(os.environ.get('APPDATA', os.getcwd()), "OmniFM")
    else:
        # Linux: /home/namauser/.config/omnifm
        CONFIG_DIR = os.path.join(os.path.expanduser("~"), ".config", "omnifm")

# Buat folder config jika belum ada
if not os.path.exists(CONFIG_DIR):
    try:
        os.makedirs(CONFIG_DIR)
    except Exception as e:
        print(f"Gagal buat folder config: {e}")
        CONFIG_DIR = os.getcwd() # Fallback ke folder script jika gagal

# Path File JSON Akhir
CONFIG_FILE = os.path.join(CONFIG_DIR, "omni_config.json")

print(f"Menggunakan Config di: {CONFIG_FILE}") # Debugging info

# Default Terminal tergantung OS
DEFAULT_TERM = "cmd" if IS_WINDOWS else "x-terminal-emulator"

DEFAULT_CONFIG = {
    "last_path": os.getcwd(),
    "font_path": "ugly.ttf",
    "font_name": "ugly_betty vol 0.2",
    "theme": {
        "bg_primary": "#1e1e2e",    # Background Utama
        "bg_secondary": "#313244",  # Background Panel/Bar
        "fg_primary": "#cdd6f4",    # Teks Utama
        "fg_accent": "#89b4fa",     # Aksen Biru
        "fg_green": "#a6e3a1",      # Aksen Hijau
        "fg_warn": "#fab387",       # Aksen Oranye
        "fg_danger": "#f38ba8",     # Aksen Merah
        "selection": "#45475a"      # Warna Seleksi
    },
    "show_hidden_startup": False,
    "terminal_cmd": DEFAULT_TERM
}

def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r') as f:
                saved = json.load(f)
                config = DEFAULT_CONFIG.copy()
                config.update(saved)
                if "theme" in saved:
                    config["theme"] = DEFAULT_CONFIG["theme"].copy()
                    config["theme"].update(saved["theme"])
                return config
        except: return DEFAULT_CONFIG
    return DEFAULT_CONFIG

def save_config_file(config_data):
    try:
        with open(CONFIG_FILE, 'w') as f: json.dump(config_data, f, indent=4)
    except Exception as e: print(f"Gagal save config: {e}")

APP_CONFIG = load_config()
THEME = APP_CONFIG["theme"]

# Konfigurasi Font
PATH_FILE_TTF = APP_CONFIG["font_path"]
NAMA_FONT     = APP_CONFIG["font_name"]
FONT_SIZE_UI  = 10
FONT_SIZE_LIST= 11

def load_custom_font_windows(font_path):
    if IS_WINDOWS and os.path.exists(font_path):
        try:
            gdi32 = ctypes.WinDLL("gdi32")
            gdi32.AddFontResourceExW(font_path, 0x10, 0)
        except: pass

load_custom_font_windows(PATH_FILE_TTF) 

# Definisi Font
UI_FONT = (NAMA_FONT, FONT_SIZE_UI)
UI_FONT_BOLD = (NAMA_FONT, FONT_SIZE_UI, "bold")
LIST_FONT = (NAMA_FONT, FONT_SIZE_LIST)

def format_size(bytes_size):
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_size < 1024: return f"{bytes_size:.2f} {unit}"
        bytes_size /= 1024

