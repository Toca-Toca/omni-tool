<h1 align="center">🖥️ Omni Tool (File Manager)</h1>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Tkinter-GUI-orange?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Psutil-System_Integration-green?style=for-the-badge" />
</p>

<p align="center">
  <b>The Ultimate File Manager and System Utility in Python</b>
</p>

## 📖 Overview

Omni Tool (UltimateFileManagerV24) is a highly customized desktop file manager built from scratch. It merges standard file operations (copy, paste, rename, delete) with advanced system hardware monitoring, all wrapped in a sleek, completely customizable Tkinter interface.

## ✨ Features

- **Advanced File Management:** Navigate, edit, and organize files quickly.
- **Integrated System Monitors:** Real-time RAM and Storage tracking using custom analog gauges directly in the UI.
- **Custom Font Parsing:** Built-in TTF binary parser to automatically read metadata from TrueType fonts.
- **Complete Customization:** Fully editable color themes and font paths saved automatically via JSON.
- **Deep System Info:** A "Fastfetch" style modal displaying OS, Kernel, Memory, CPU, and Network information.

## 📂 Structure

```text
omni-tool/
├── gui/
│   ├── gauge.py          # Analog canvas UI component
│   └── main_window.py    # Main Application Window and Logic
├── utils/
│   ├── config.py         # OS config and theme loader
│   └── font_parser.py    # Binary TTF metadata parser
├── main.py               # Entry point
└── requirements.txt
```

## 🚀 Getting Started

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Toca-Toca/omni-tool.git
   cd omn-tool
   ```
2. **Install requirements:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Run Omni Tool:**
   ```bash
   python main.py
   ```
