<h1 align="center">🖥️ Omni Tool (File Manager)</h1>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Tkinter-GUI_Framework-orange?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Psutil-System_Monitor-green?style=for-the-badge" />
  <img src="https://img.shields.io/badge/35K%2B_Lines-Feature_Rich-purple?style=for-the-badge" />
</p>

<p align="center">
  <b>📁 A fully custom-built desktop file manager and system utility application with integrated hardware monitoring, custom analog gauges, TTF font parsing, and a completely themeable Tkinter interface.</b>
</p>

---

## 📖 Overview

Omni Tool (internally versioned as **UltimateFileManagerV24**) is a massive desktop application built entirely from scratch using **Python** and **Tkinter**. With a main window module spanning **35,900+ bytes** of hand-written GUI code, it goes far beyond a basic file browser — combining full file management capabilities with real-time system hardware monitoring, a custom TrueType font binary parser, and a deeply customizable theming engine.

Every UI component — from the analog gauge meters to the file list rendering — is custom-drawn using Tkinter's Canvas API, with no external UI libraries or frameworks.

## ✨ Key Features

### 📂 Advanced File Management
- Full file system navigation with directory tree browsing
- File operations: copy, paste, rename, move, delete
- Quick search and filtering capabilities
- Breadcrumb-style path navigation
- Context menus with common file operations

### 📊 Integrated System Monitors
- **Real-time RAM usage** — Live analog gauge showing current memory utilization
- **Storage tracking** — Disk space monitoring with visual gauge representation
- Custom-drawn analog gauges using `tkinter.Canvas` with mathematical arc/needle calculations
- Color-coded severity indicators:
  - 🟢 Green: Normal usage
  - 🟡 Yellow: Warning threshold (>60%)
  - 🔴 Red: Critical usage (>85%)

### 🔤 Custom Font Engine
- Built-in **TrueType (.ttf) binary parser** (`font_parser.py`)
- Reads raw font metadata directly from TTF binary structure
- Extracts font family name, style, version, and other metadata tables
- Supports Windows font registration via `ctypes` and `gdi32.dll`

### 🎨 Complete Theming System
- Fully editable color themes (background, foreground, accent colors)
- Custom font path configuration
- Theme preferences persisted automatically via JSON config files
- OS-aware configuration loading (`utils/config.py`)
- "Fastfetch"-style system info modal displaying OS, Kernel, Memory, CPU, and Network details

## 📂 Project Structure

```text
omni-tool/
├── .github/workflows/
│   └── python-publish.yml       # PyPI publish workflow
├── gui/
│   ├── main_window.py           # 🧠 Main application window (35KB)
│   │                             #    └─ UltimateFileManagerV24 class
│   │                             #    └─ File operations, UI, context menus
│   └── gauge.py                 # 📊 Custom analog gauge Canvas widget
│                                  #    └─ Arc drawing, needle math, color thresholds
├── utils/
│   ├── config.py                # ⚙️ Theme/config loader with OS detection
│   └── font_parser.py           # 🔤 Binary TTF metadata parser
├── main.py                      # 🚀 Entry point (Tk root + app init)
└── requirements.txt             # Dependencies (psutil)
```

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| **Tkinter** | Complete GUI framework (Canvas, widgets, event bindings) |
| **Psutil** | Cross-platform system monitoring (RAM, disk, CPU) |
| **ctypes** | Windows API integration for custom font loading (gdi32.dll) |
| **JSON** | Theme/config persistence |
| **struct** | Binary TTF file parsing |

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- Tkinter (included with Python on most platforms)

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Toca-Toca/omni-tool.git
   cd omni-tool
   ```

2. **Install requirements:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run Omni Tool:**
   ```bash
   python main.py
   ```

## 🎨 Architecture

```
┌────────────────────────────────────────────┐
│            main.py (Entry Point)             │
└─────────────────────┬──────────────────────┘
                      │
         ┌───────────┴───────────┐
         │   gui/ (UI Layer)      │
         ├───────────────────────┤
         │ main_window.py        │
         │ (File Manager + UI)   │
         ├───────────────────────┤
         │ gauge.py              │
         │ (Analog Gauge Widget) │
         └───────────┬───────────┘
                      │
         ┌───────────┴───────────┐
         │  utils/ (Core Layer)   │
         ├───────────────────────┤
         │ config.py             │
         │ (Theme/OS Config)     │
         ├───────────────────────┤
         │ font_parser.py        │
         │ (TTF Binary Parser)   │
         └───────────────────────┘
```

## 📝 Technical Highlights

- **Zero External UI Dependencies**: The entire GUI is built with standard Tkinter — no PyQt, no web views, no Electron.
- **Mathematical Gauge Rendering**: Analog gauges use trigonometric calculations (`math.cos`, `math.sin`) to render precise needle positions on Canvas arcs.
- **Binary File Parsing**: The TTF font parser reads raw bytes using Python's `struct` module, parsing offset tables, name records, and font metadata directly from binary data.
- **Catppuccin-Inspired Theme**: The default dark theme uses a Catppuccin Mocha-inspired color palette (`#1e1e2e`, `#cdd6f4`, `#a6e3a1`, etc.).

## 📄 License

This project is open source. Feel free to learn from it and build upon it.

---

<p align="center">
  <i>Built with 🐍 Python and ❤️ by <a href="https://github.com/Toca-Toca">Toca-Toca</a></i>
</p>
