import customtkinter as ctk

ACCENT = ("#2563eb", "#3b82f6")
ACCENT_HOVER = ("#1d4ed8", "#2563eb")
SUCCESS = ("#15803d", "#4ade80")
DANGER = ("#b91c1c", "#f87171")
CARD = ("#ffffff", "#1e293b")
BG = ("#f1f5f9", "#0f172a")
MUTED = ("#64748b", "#94a3b8")
CANVAS_BG = "#fafafa"  # полотно завжди світле, щоб будь-які кольори ліній читалися

FONT_FAMILY = "Inter"


def setup() -> None:
    ctk.set_appearance_mode("system")
    ctk.set_default_color_theme("blue")


def font(size: int = 13, weight: str = "normal") -> ctk.CTkFont:
    return ctk.CTkFont(size=size, weight=weight)
