import tkinter as tk

import customtkinter as ctk

from ..models import FractalSpec
from . import theme


class Card(ctk.CTkFrame):
    def __init__(self, master, title: str | None = None, **kw):
        super().__init__(master, fg_color=theme.CARD, corner_radius=14, **kw)
        if title:
            ctk.CTkLabel(self, text=title, font=theme.font(12, "bold"),
                         text_color=theme.MUTED, anchor="w").pack(fill="x", padx=14, pady=(12, 4))


class InfoPanel(Card):
    ROWS = ("Екземпляр", "Клас", "Аксіома", "Правила", "Кут", "Ітерацій", "Стиль")

    def __init__(self, master):
        super().__init__(master, "ПАРАМЕТРИ ЕКЗЕМПЛЯРА")
        self._values: dict[str, ctk.CTkLabel] = {}
        grid = ctk.CTkFrame(self, fg_color="transparent")
        grid.pack(fill="x", padx=14, pady=(0, 12))
        grid.columnconfigure(1, weight=1)
        for i, row in enumerate(self.ROWS):
            ctk.CTkLabel(grid, text=row, text_color=theme.MUTED, font=theme.font(12),
                         anchor="w").grid(row=i, column=0, sticky="nw", pady=2, padx=(0, 10))
            val = ctk.CTkLabel(grid, text="—", font=theme.font(12, "bold"), anchor="w",
                               justify="left", wraplength=190)
            val.grid(row=i, column=1, sticky="ew", pady=2)
            self._values[row] = val

    def show(self, spec: FractalSpec) -> None:
        rules = "\n".join(f"{k} → {v}" for k, v in spec.rules.items())
        st = spec.style
        data = {
            "Екземпляр": spec.name,
            "Клас": spec.fractal_type,
            "Аксіома": spec.axiom,
            "Правила": rules,
            "Кут": f"{spec.angle:g}°",
            "Ітерацій": str(spec.iterations),
            "Стиль": f"{st.color}, {st.thickness:g}px, {st.line_type}",
        }
        for k, v in data.items():
            self._values[k].configure(text=v)


class ChainPanel(Card):
    PREVIEW_LIMIT = 20_000

    def __init__(self, master):
        super().__init__(master, "ВИВЕДЕНИЙ ЛАНЦЮЖОК")
        self.counter = ctk.CTkLabel(self, text="", text_color=theme.MUTED, font=theme.font(11))
        self.counter.place(relx=1.0, x=-14, y=12, anchor="ne")
        self.text = ctk.CTkTextbox(self, wrap="char", corner_radius=10,
                                   font=ctk.CTkFont(family="monospace", size=12),
                                   fg_color=("#f1f5f9", "#0f172a"))
        self.text.pack(fill="both", expand=True, padx=12, pady=(0, 12))

    def set_chain(self, chain: str) -> None:
        self.clear()
        preview = chain if len(chain) <= self.PREVIEW_LIMIT else (
            chain[: self.PREVIEW_LIMIT] + "\n... [обрізано для відображення]")
        self.text.insert("1.0", preview)
        self.counter.configure(text=f"{len(chain):,} симв.")

    def clear(self) -> None:
        self.text.delete("1.0", "end")
        self.counter.configure(text="")


class CanvasPanel(Card):
    def __init__(self, master):
        super().__init__(master, "ГРАФІЧНЕ ПОДАННЯ")
        self.canvas = tk.Canvas(self, bg=theme.CANVAS_BG, highlightthickness=0, bd=0)
        self.canvas.pack(fill="both", expand=True, padx=12, pady=(0, 12))


class StatusBar(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color=theme.CARD, corner_radius=12, height=40)
        self.badge = ctk.CTkLabel(self, text="", width=70, corner_radius=8,
                                  font=theme.font(11, "bold"), text_color="white")
        self.badge.pack(side="left", padx=(10, 10), pady=8)
        self.message = ctk.CTkLabel(self, text="", anchor="w", font=theme.font(12))
        self.message.pack(side="left", fill="x", expand=True)

    def show(self, text: str, ok: bool = True) -> None:
        self.badge.configure(text="УСПІХ" if ok else "ПОМИЛКА",
                             fg_color="#16a34a" if ok else "#dc2626")
        self.message.configure(text=text)
