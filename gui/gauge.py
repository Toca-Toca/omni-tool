import tkinter as tk
import math
from utils.config import THEME, UI_FONT_BOLD

    def __init__(self, parent, width=180, height=130, title="Gauge", line_color="#00d1b2"):
        super().__init__(parent, width=width, height=height, bg=THEME["bg_primary"], highlightthickness=0)
        self.width = width; self.height = height; self.title = title; self.line_color = line_color
        self.cx = width / 2; self.cy = height - 20; self.radius = min(width, height) - 40
        self.draw_gauge_background()
        self.needle = self.create_line(self.cx, self.cy, self.cx, self.cy - self.radius, fill="red", width=3)
        self.text_value = self.create_text(self.cx, self.cy - 30, text="0%", fill="white", font=UI_FONT_BOLD) 
        self.create_text(self.cx, self.height - 10, text=self.title, fill="#a6adc8", font=("Arial", 9))
    def draw_gauge_background(self):
        self.create_arc(self.cx - self.radius, self.cy - self.radius, self.cx + self.radius, self.cy + self.radius, start=0, extent=180, style=tk.ARC, outline=THEME["bg_secondary"], width=8)
    def update_value(self, value):
        self.itemconfig(self.text_value, text=f"{value:.1f}%")
        angle = 180 - (value / 100) * 180; angle_rad = math.radians(angle)
        x_dest = self.cx + self.radius * math.cos(angle_rad); y_dest = self.cy - self.radius * math.sin(angle_rad)
        self.coords(self.needle, self.cx, self.cy, x_dest, y_dest)
        if value > 85: self.itemconfig(self.needle, fill=THEME["fg_danger"])
        elif value > 60: self.itemconfig(self.needle, fill=THEME["fg_warn"])
        else: self.itemconfig(self.needle, fill=self.line_color)

