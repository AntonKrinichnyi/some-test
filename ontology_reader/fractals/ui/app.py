from tkinter import filedialog, messagebox

import customtkinter as ctk

from ..derivation import ChainDerivationEngine
from ..models import FractalSpec, OntologyError
from ..ontology import OntologyReader
from ..presets import DEFAULT_SPECS
from ..renderer import CanvasFractalRenderer
from . import theme
from .panels import CanvasPanel, ChainPanel, InfoPanel, StatusBar


class FractalApp(ctk.CTk):
    def __init__(self):
        theme.setup()
        super().__init__(fg_color=theme.BG)
        self.title("ЛР №2 — Конструктивно-продукційна модель фракталів")
        self.geometry("1180x740")
        self.minsize(900, 600)

        self.reader = OntologyReader()
        self.engine = ChainDerivationEngine()
        self.renderer = CanvasFractalRenderer()
        self.specs: list[FractalSpec] = list(DEFAULT_SPECS)
        self.current_chain = ""

        self._build_ui()
        self._refresh_specs()
        self.status.show("Завантажено вбудовані приклади. Можна вибрати .owl/.rdf/.owx "
                         "файл або одразу побудувати фрактал.")

    # ---------- UI ----------
    def _build_ui(self) -> None:
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        side = ctk.CTkFrame(self, fg_color="transparent", width=340)
        side.grid(row=0, column=0, sticky="ns", padx=(16, 8), pady=(16, 8))
        side.grid_propagate(False)
        side.rowconfigure(2, weight=1)
        side.columnconfigure(0, weight=1)

        self._build_controls(side).grid(row=0, column=0, sticky="ew", pady=(0, 10))
        self.info = InfoPanel(side)
        self.info.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        self.chain_panel = ChainPanel(side)
        self.chain_panel.grid(row=2, column=0, sticky="nsew")

        self.canvas_panel = CanvasPanel(self)
        self.canvas_panel.grid(row=0, column=1, sticky="nsew", padx=(8, 16), pady=(16, 8))

        self.status = StatusBar(self)
        self.status.grid(row=1, column=0, columnspan=2, sticky="ew", padx=16, pady=(0, 16))

    def _build_controls(self, parent) -> ctk.CTkFrame:
        card = ctk.CTkFrame(parent, fg_color=theme.CARD, corner_radius=14)
        ctk.CTkLabel(card, text="Фрактали · онтологія", font=theme.font(17, "bold"),
                     anchor="w").pack(fill="x", padx=14, pady=(14, 2))
        ctk.CTkLabel(card, text="L-системи за екземплярами OWL", text_color=theme.MUTED,
                     font=theme.font(12), anchor="w").pack(fill="x", padx=14, pady=(0, 10))

        def button(text, cmd, primary=False):
            b = ctk.CTkButton(
                card, text=text, command=cmd, height=36, corner_radius=10,
                font=theme.font(13, "bold" if primary else "normal"),
                fg_color=theme.ACCENT if primary else ("#e2e8f0", "#334155"),
                hover_color=theme.ACCENT_HOVER if primary else ("#cbd5e1", "#475569"),
                text_color="white" if primary else ("#0f172a", "#e2e8f0"),
            )
            b.pack(fill="x", padx=14, pady=4)
            return b

        button("📂  Завантажити онтологію", self.on_load_file)
        self.combo = ctk.CTkOptionMenu(card, values=[""], command=lambda _v: self.on_select(),
                                       height=36, corner_radius=10, dynamic_resizing=False)
        self.combo.pack(fill="x", padx=14, pady=4)
        button("Вивести ланцюжок", self.on_derive)
        button("▶  Побудувати на полотні", self.on_draw, primary=True)

        self.mode = ctk.CTkSegmentedButton(
            card, values=["Системна", "Світла", "Темна"], command=self._set_mode)
        self.mode.set("Системна")
        self.mode.pack(fill="x", padx=14, pady=(8, 14))
        return card

    def _set_mode(self, label: str) -> None:
        ctk.set_appearance_mode({"Системна": "system", "Світла": "light", "Темна": "dark"}[label])

    # ---------- state ----------
    def _refresh_specs(self) -> None:
        names = [s.name for s in self.specs]
        self.combo.configure(values=names)
        if names:
            self.combo.set(names[0])
            self.on_select()

    def _selected(self) -> FractalSpec:
        name = self.combo.get()
        for s in self.specs:
            if s.name == name:
                return s
        raise OntologyError("Не вибрано екземпляр фракталу.")

    # ---------- handlers ----------
    def on_load_file(self) -> None:
        path = filedialog.askopenfilename(
            title="Виберіть файл онтології",
            filetypes=[("OWL / RDF / OWX files", "*.owl *.rdf *.owx *.xml"), ("All files", "*.*")],
        )
        if not path:
            return
        try:
            self.specs = self.reader.load_from_file(path)
            self.current_chain = ""
            self.chain_panel.clear()
            self.canvas_panel.canvas.delete("all")
            self._refresh_specs()
            self.status.show(f"Файл завантажено ({path}). Знайдено екземплярів: {len(self.specs)}.")
        except OntologyError as exc:
            self.status.show(str(exc), ok=False)
            messagebox.showwarning("Помилка завантаження онтології", str(exc))
        except Exception as exc:
            self.status.show(f"Непередбачена помилка: {exc}", ok=False)

    def on_select(self) -> None:
        try:
            spec = self._selected()
        except OntologyError as exc:
            self.status.show(str(exc), ok=False)
            return
        self.current_chain = ""
        self.chain_panel.clear()
        self.info.show(spec)
        self.status.show(f"Вибрано екземпляр «{spec.name}».")

    def on_derive(self) -> None:
        try:
            spec = self._selected()
            self.current_chain = self.engine.derive_full_chain(spec)
            self.chain_panel.set_chain(self.current_chain)
            self.status.show(f"Виведення для «{spec.name}» виконано. "
                             f"Довжина ланцюжка: {len(self.current_chain):,} символів.")
        except OntologyError as exc:
            self.status.show(str(exc), ok=False)
            messagebox.showerror("Помилка виведення", str(exc))
        except Exception as exc:
            self.status.show(f"Непередбачена помилка під час виведення: {exc}", ok=False)

    def on_draw(self) -> None:
        try:
            spec = self._selected()
            if not self.current_chain:
                self.current_chain = self.engine.derive_full_chain(spec)
                self.chain_panel.set_chain(self.current_chain)
            count = self.renderer.render(self.canvas_panel.canvas, spec, self.current_chain)
            self.status.show(f"Фрактал «{spec.name}» побудовано (відрізків: {count:,}).")
        except OntologyError as exc:
            self.status.show(str(exc), ok=False)
            messagebox.showerror("Помилка малювання", str(exc))
        except Exception as exc:
            self.status.show(f"Непередбачена помилка під час малювання: {exc}", ok=False)
