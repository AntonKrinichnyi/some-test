import customtkinter as ctk

# (светлая, тёмная) — палитра «полночь + фиолетовый/бирюзовый»
BG = ("#ede9fe", "#0b1020")
PANEL = ("#faf5ff", "#141a2e")
PANEL_ALT = ("#f3e8ff", "#1b2340")
BORDER = ("#d8b4fe", "#2a3358")
TEXT = ("#1e1b4b", "#e8ecff")
MUTED = ("#6b21a8", "#8a94c4")

ACCENT = ("#7c3aed", "#8b5cf6")
ACCENT_HOVER = ("#6d28d9", "#7c3aed")
TEAL = ("#0d9488", "#2dd4bf")
OK = "#10b981"
ERR = "#f43f5e"

PAPER = "#fdf8ee"       # полотно «миллиметровка» всегда светлое — читаются любые цвета линий
GRID = "#eadfc8"
PAPER_INK = "#c9b88f"


def setup() -> None:
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("dark-blue")


def font(size: int = 13, weight: str = "normal") -> ctk.CTkFont:
    return ctk.CTkFont(size=size, weight=weight)


def mono(size: int = 12) -> ctk.CTkFont:
    return ctk.CTkFont(family="monospace", size=size)
