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
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        self._build_header().grid(row=0, column=0, sticky="ew", padx=18, pady=(16, 10))

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.grid(row=1, column=0, sticky="nsew", padx=18)
        body.columnconfigure(0, weight=1)
        body.rowconfigure(0, weight=1)

        self.canvas_panel = CanvasPanel(body)
        self.canvas_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        inspector = ctk.CTkFrame(body, fg_color="transparent", width=330)
        inspector.grid(row=0, column=1, sticky="ns")
        inspector.grid_propagate(False)
        inspector.columnconfigure(0, weight=1)
        inspector.rowconfigure(1, weight=1)
        self.info = InfoPanel(inspector)
        self.info.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        self.chain_panel = ChainPanel(inspector)
        self.chain_panel.grid(row=1, column=0, sticky="nsew")

        self.status = StatusBar(self)
        self.status.grid(row=2, column=0, sticky="ew", padx=18, pady=(12, 16))

    def _build_header(self) -> ctk.CTkFrame:
        bar = ctk.CTkFrame(self, fg_color=theme.PANEL, corner_radius=26,
                           border_width=1, border_color=theme.BORDER)
        ctk.CTkLabel(bar, text="◬", font=theme.font(26, "bold"),
                     text_color=theme.ACCENT).pack(side="left", padx=(20, 8), pady=12)
        titles = ctk.CTkFrame(bar, fg_color="transparent")
        titles.pack(side="left", padx=(0, 18))
        ctk.CTkLabel(titles, text="Fractal Lab", font=theme.font(17, "bold"),
                     text_color=theme.TEXT, anchor="w").pack(fill="x")
        ctk.CTkLabel(titles, text="L-системи з онтології OWL", font=theme.font(11),
                     text_color=theme.MUTED, anchor="w").pack(fill="x")

        def pill(text, cmd, primary=False):
            b = ctk.CTkButton(
                bar, text=text, command=cmd, height=38, corner_radius=19,
                font=theme.font(13, "bold"),
                fg_color=theme.ACCENT if primary else theme.PANEL_ALT,
                hover_color=theme.ACCENT_HOVER if primary else theme.BORDER,
                text_color="white" if primary else theme.TEXT,
                border_width=0 if primary else 1, border_color=theme.BORDER,
            )
            b.pack(side="left", padx=4)
            return b

        pill("⤒  Онтологія", self.on_load_file)
        self.combo = ctk.CTkOptionMenu(
            bar, values=[""], command=lambda _v: self.on_select(), height=38, width=210,
            corner_radius=19, dynamic_resizing=False, fg_color=theme.PANEL_ALT,
            button_color=theme.BORDER, button_hover_color=theme.ACCENT,
            text_color=theme.TEXT, font=theme.font(13))
        self.combo.pack(side="left", padx=4)
        pill("Вивести ланцюжок", self.on_derive)
        pill("▶  Побудувати", self.on_draw, primary=True)

        self.mode = ctk.CTkSegmentedButton(
            bar, values=["Системна", "Світла", "Темна"], command=self._set_mode,
            selected_color=theme.ACCENT, selected_hover_color=theme.ACCENT_HOVER,
            unselected_color=theme.PANEL_ALT, text_color=theme.TEXT, corner_radius=16)
        self.mode.set("Темна")
        self.mode.pack(side="right", padx=18)
        return bar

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
            self.canvas_panel.clear()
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
