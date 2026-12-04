import tkinter as tk

import customtkinter as ctk

from ..models import FractalSpec
from . import theme


class Section(ctk.CTkFrame):
    """Секция с цветной полоской-маркером и заголовком."""

    def __init__(self, master, title: str, accent=theme.ACCENT, **kw):
        super().__init__(master, fg_color=theme.PANEL, corner_radius=22,
                         border_width=1, border_color=theme.BORDER, **kw)
        head = ctk.CTkFrame(self, fg_color="transparent")
        head.pack(fill="x", padx=18, pady=(14, 6))
        ctk.CTkFrame(head, width=5, height=16, corner_radius=3, fg_color=accent).pack(side="left")
        ctk.CTkLabel(head, text=title, font=theme.font(13, "bold"),
                     text_color=theme.TEXT).pack(side="left", padx=(8, 0))
        self.head = head


class InfoPanel(Section):
    ROWS = ("Екземпляр", "Клас", "Аксіома", "Правила", "Кут", "Ітерацій", "Стиль")

    def __init__(self, master):
        super().__init__(master, "Екземпляр", theme.TEAL)
        self.swatch = ctk.CTkFrame(self.head, width=22, height=22, corner_radius=11,
                                   fg_color=theme.PANEL_ALT, border_width=2,
                                   border_color=theme.BORDER)
        self.swatch.pack(side="right")

        self.title_label = ctk.CTkLabel(self, text="—", font=theme.font(20, "bold"),
                                        text_color=theme.TEXT, anchor="w", wraplength=270)
        self.title_label.pack(fill="x", padx=18)
        self.class_label = ctk.CTkLabel(self, text="", font=theme.font(12),
                                        text_color=theme.TEAL, anchor="w")
        self.class_label.pack(fill="x", padx=18, pady=(0, 8))

        self._values: dict[str, ctk.CTkLabel] = {}
        grid = ctk.CTkFrame(self, fg_color=theme.PANEL_ALT, corner_radius=14)
        grid.pack(fill="x", padx=14, pady=(0, 14))
        grid.columnconfigure(1, weight=1)
        for i, row in enumerate(r for r in self.ROWS if r not in ("Екземпляр", "Клас")):
            ctk.CTkLabel(grid, text=row.upper(), text_color=theme.MUTED, font=theme.font(10, "bold"),
                         anchor="w").grid(row=i, column=0, sticky="nw", padx=(12, 10), pady=5)
            val = ctk.CTkLabel(grid, text="—", font=theme.mono(12), anchor="w", justify="left",
                               text_color=theme.TEXT, wraplength=170)
            val.grid(row=i, column=1, sticky="ew", pady=5, padx=(0, 10))
            self._values[row] = val

    def show(self, spec: FractalSpec) -> None:
        st = spec.style
        self.title_label.configure(text=spec.name)
        self.class_label.configure(text=spec.fractal_type)
        try:
            self.swatch.configure(fg_color=st.color)
        except Exception:
            pass
        data = {
            "Аксіома": spec.axiom,
            "Правила": "\n".join(f"{k} → {v}" for k, v in spec.rules.items()),
            "Кут": f"{spec.angle:g}°",
            "Ітерацій": str(spec.iterations),
            "Стиль": f"{st.color}\n{st.thickness:g}px · {st.line_type}",
        }
        for k, v in data.items():
            self._values[k].configure(text=v)


class ChainPanel(Section):
    PREVIEW_LIMIT = 20_000

    def __init__(self, master):
        super().__init__(master, "Ланцюжок", theme.ACCENT)
        self.counter = ctk.CTkLabel(self.head, text="", text_color=theme.MUTED, font=theme.font(11))
        self.counter.pack(side="right")
        self.text = ctk.CTkTextbox(self, wrap="char", corner_radius=14, font=theme.mono(12),
                                   fg_color=theme.PANEL_ALT, text_color=theme.TEXT)
        self.text.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    def set_chain(self, chain: str) -> None:
        self.clear()
        preview = chain if len(chain) <= self.PREVIEW_LIMIT else (
            chain[: self.PREVIEW_LIMIT] + "\n... [обрізано для відображення]")
        self.text.insert("1.0", preview)
        self.counter.configure(text=f"{len(chain):,} симв.")

    def clear(self) -> None:
        self.text.delete("1.0", "end")
        self.counter.configure(text="")


class CanvasPanel(ctk.CTkFrame):
    """Полотно-«міліметрівка» в рамці; сітка малюється під фракталом (тег 'grid')."""

    CELL = 32

    def __init__(self, master):
        super().__init__(master, fg_color=theme.PANEL, corner_radius=26,
                         border_width=1, border_color=theme.BORDER)
        self.canvas = tk.Canvas(self, bg=theme.PAPER, highlightthickness=0, bd=0)
        self.canvas.pack(fill="both", expand=True, padx=10, pady=10)
        self.canvas.bind("<Configure>", lambda _e: self._draw_grid())

    def _draw_grid(self) -> None:
        c = self.canvas
        c.delete("grid")
        w, h = c.winfo_width(), c.winfo_height()
        for x in range(self.CELL, w, self.CELL):
            for y in range(self.CELL, h, self.CELL):
                c.create_oval(x - 1, y - 1, x + 1, y + 1, fill=theme.PAPER_INK,
                              outline="", tags="grid")
        c.tag_lower("grid")

    def clear(self) -> None:
        self.canvas.delete("fractal")


class StatusBar(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color=theme.PANEL, corner_radius=20,
                         border_width=1, border_color=theme.BORDER, height=44)
        self.dot = ctk.CTkFrame(self, width=10, height=10, corner_radius=5, fg_color=theme.OK)
        self.dot.pack(side="left", padx=(16, 8), pady=17)
        self.tag = ctk.CTkLabel(self, text="", font=theme.font(11, "bold"), width=64, anchor="w")
        self.tag.pack(side="left")
        self.message = ctk.CTkLabel(self, text="", anchor="w", font=theme.font(12),
                                    text_color=theme.TEXT)
        self.message.pack(side="left", fill="x", expand=True, padx=(0, 14))

    def show(self, text: str, ok: bool = True) -> None:
        color = theme.OK if ok else theme.ERR
        self.dot.configure(fg_color=color)
        self.tag.configure(text="УСПІХ" if ok else "ПОМИЛКА", text_color=color)
        self.message.configure(text=text)
