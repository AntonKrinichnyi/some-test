import math
import tkinter as tk
from dataclasses import dataclass, field
from tkinter import filedialog, messagebox, ttk
import xml.etree.ElementTree as ET


@dataclass
class VisualStyle:
    color: str = "#1f6feb"
    thickness: float = 1.5
    line_type: str = "solid"  # "solid" или "dashed"


@dataclass
class FractalSpec:
    name: str
    fractal_type: str
    axiom: str
    rules: dict[str, str]
    angle: float
    iterations: int
    style: VisualStyle = field(default_factory=VisualStyle)


class OntologyError(Exception):
    """Ошибка работы с онтологией или данными фрактала."""


class OntologyReader:
    """
    Уровень доступа к данным онтологии (чтение .owl / .rdf / .owx).
    Умеет доставать индивидов и их свойства данных/связи из RDF/XML.
    """

    DEFAULT_SPECS: list[FractalSpec] = [
        FractalSpec(
            name="Sierpinski_Iteration3",
            fractal_type="SierpinskiTriangleFractal",
            axiom="F-G-G",
            rules={"F": "F-G+F+G-F", "G": "GG"},
            angle=120.0,
            iterations=3,
            style=VisualStyle(color="#1f6feb", thickness=1.5, line_type="solid"),
        ),
        FractalSpec(
            name="Sierpinski_Iteration4",
            fractal_type="SierpinskiTriangleFractal",
            axiom="F-G-G",
            rules={"F": "F-G+F+G-F", "G": "GG"},
            angle=120.0,
            iterations=4,
            style=VisualStyle(color="#d97706", thickness=1.2, line_type="dashed"),
        ),
        FractalSpec(
            name="Dragon_Iteration6",
            fractal_type="DragonFractal",
            axiom="FX",
            rules={"X": "X+YF+", "Y": "-FX-Y"},
            angle=90.0,
            iterations=6,
            style=VisualStyle(color="#dc2626", thickness=1.5, line_type="solid"),
        ),
    ]

    def load_from_file(self, filepath: str) -> list[FractalSpec]:
        if not filepath.lower().endswith((".owl", ".rdf", ".owx", ".xml")):
            raise OntologyError(
                "Неподдерживаемый формат файла. Выберите .owl, .rdf или .owx."
            )

        try:
            tree = ET.parse(filepath)
            root = tree.getroot()
        except ET.ParseError as exc:
            raise OntologyError(f"Ошибка разбора XML/OWL-файла: {exc}") from exc
        except OSError as exc:
            raise OntologyError(f"Не удалось открыть файл: {exc}") from exc

        specs = self._extract_specs(root)
        if not specs:
            raise OntologyError(
                "В файле не найдено готовых описаний фракталов с правилами/итерациями. "
                "Проверьте свойства индивидов в онтологии."
            )
        return specs

    def _local_name(self, tag: str) -> str:
        return tag.split("}", 1)[-1] if "}" in tag else tag

    def _extract_specs(self, root: ET.Element) -> list[FractalSpec]:
        """
        Универсальный разбор RDF/XML: ищет элементы, у которых есть
        числовые или строковые свойства (например iterationDepth, color, thickness, rule).
        """
        found: list[FractalSpec] = []

        for elem in root.iter():
            local = self._local_name(elem.tag)
            if local not in ("NamedIndividual", "Description") and not elem.attrib:
                continue

            # Имя индивида берем из rdf:about или rdf:ID
            about = ""
            for k, v in elem.attrib.items():
                if self._local_name(k) in ("about", "ID", "nodeID"):
                    about = v.split("#")[-1].split("/")[-1]
                    break

            props: dict[str, list[str]] = {}
            for child in elem:
                p_name = self._local_name(child.tag)
                text_val = (child.text or "").strip()
                res_val = ""
                for ck, cv in child.attrib.items():
                    if self._local_name(ck) in ("resource", "nodeID"):
                        res_val = cv.split("#")[-1].split("/")[-1]
                        break
                val = text_val or res_val
                if val:
                    props.setdefault(p_name, []).append(val)

            if not about and not props:
                continue

            # Пытаемся распознать экземпляр фрактала по характерным свойствам
            has_fractal_markers = any(
                k in props
                for k in (
                    "iterationDepth",
                    "iterations",
                    "iterationAmount",
                    "hasStyle",
                    "turnAngle",
                    "angle",
                )
            )
            if not has_fractal_markers:
                continue

            name = about or f"Fractal_{len(found) + 1}"
            depth = self._parse_int(
                props.get("iterationDepth")
                or props.get("iterations")
                or props.get("iterationAmount"),
                default=3,
            )
            angle = self._parse_float(
                props.get("turnAngle") or props.get("angle"),
                default=120.0,
            )
            color = (props.get("color") or ["#1f6feb"])[0]
            thickness = self._parse_float(props.get("thickness"), default=1.5)
            line_type = (props.get("lineType") or ["solid"])[0]

            # Если в онтологии указан тип Дракона — подставляем его L-систему, иначе Серпинского
            type_hint = " ".join(props.get("type", []) + [name])
            if "dragon" in type_hint.lower():
                axiom = "FX"
                rules = {"X": "X+YF+", "Y": "-FX-Y"}
                f_type = "DragonFractal"
                if "turnAngle" not in props and "angle" not in props:
                    angle = 90.0
            else:
                axiom = "F-G-G"
                rules = {"F": "F-G+F+G-F", "G": "GG"}
                f_type = "SierpinskiTriangleFractal"
                if "turnAngle" not in props and "angle" not in props:
                    angle = 120.0

            found.append(
                FractalSpec(
                    name=name,
                    fractal_type=f_type,
                    axiom=axiom,
                    rules=rules,
                    angle=angle,
                    iterations=depth,
                    style=VisualStyle(
                        color=self._normalize_color(color),
                        thickness=max(0.5, min(thickness, 10.0)),
                        line_type="dashed" if "dash" in line_type.lower() else "solid",
                    ),
                )
            )

        return found

    @staticmethod
    def _parse_int(vals: list[str] | None, default: int) -> int:
        if not vals:
            return default
        try:
            val = int(float(vals[0]))
            return max(0, min(val, 12))  # защита от зависания на огромной глубине
        except ValueError:
            return default

    @staticmethod
    def _parse_float(vals: list[str] | None, default: float) -> float:
        if not vals:
            return default
        try:
            return float(vals[0])
        except ValueError:
            return default

    @staticmethod
    def _normalize_color(raw: str) -> str:
        allowed_tk_colors = {
            "red",
            "green",
            "blue",
            "orange",
            "cyan",
            "black",
            "purple",
            "yellow",
        }
        cleaned = raw.strip().strip('"').strip("'")
        if cleaned.startswith("#") and len(cleaned) in (4, 7):
            return cleaned
        if cleaned.lower() in allowed_tk_colors:
            return cleaned.lower()
        return "#1f6feb"


class ChainDerivationEngine:
    """
    Внутренний исполнитель конструктивно-продукционной модели:
    выполняет полное выведение цепочки символов за заданное число итераций.
    """

    def derive_full_chain(self, spec: FractalSpec) -> str:
        if spec.iterations < 0:
            raise OntologyError("Количество итераций не может быть отрицательным.")

        current_chain = spec.axiom
        for _ in range(spec.iterations):
            next_chars: list[str] = []
            for ch in current_chain:
                next_chars.append(spec.rules.get(ch, ch))
            current_chain = "".join(next_chars)

            # Предохранитель от слишком длинной строки в UI
            if len(current_chain) > 250_000:
                raise OntologyError(
                    "Цепочка символов превысила лимит (250 000 символов). "
                    "Уменьшите глубину итераций."
                )

        return current_chain


class CanvasFractalRenderer:
    """
    Разбирает выведенную цепочку символов и рисует геометрию на tk.Canvas.
    Символы:
      F, G -> шаг вперёд с рисованием отрезка
      +    -> поворот влево на угол spec.angle
      -    -> поворот вправо на угол spec.angle
      X, Y -> вспомогательные нетерминальные символы (не рисуют напрямую)
    """

    def render(self, canvas: tk.Canvas, spec: FractalSpec, chain: str) -> int:
        canvas.delete("all")
        width = max(canvas.winfo_width(), 400)
        height = max(canvas.winfo_height(), 300)

        if not chain:
            raise OntologyError("Пустая цепочка символов — нечего отрисовать.")

        # Сначала прогоняем виртуальный проход, чтобы вписать фрактал в холст
        points: list[tuple[float, float, float, float]] = []
        x, y = 0.0, 0.0
        heading = 0.0
        step = 10.0

        min_x = max_x = x
        min_y = max_y = y

        for ch in chain:
            if ch in ("F", "G"):
                rad = math.radians(heading)
                nx = x + step * math.cos(rad)
                ny = y + step * math.sin(rad)
                points.append((x, y, nx, ny))
                x, y = nx, ny
                min_x, max_x = min(min_x, x), max(max_x, x)
                min_y, max_y = min(min_y, y), max(max_y, y)
            elif ch == "+":
                heading -= spec.angle
            elif ch == "-":
                heading += spec.angle

        if not points:
            raise OntologyError("В цепочке нет команд отрисовки ('F' или 'G').")

        span_x = max(max_x - min_x, 1e-6)
        span_y = max(max_y - min_y, 1e-6)
        pad = 40.0
        scale = min((width - 2 * pad) / span_x, (height - 2 * pad) / span_y)

        offset_x = (width - span_x * scale) / 2.0 - min_x * scale
        offset_y = (height - span_y * scale) / 2.0 - min_y * scale

        dash_pattern = (6, 4) if spec.style.line_type == "dashed" else None

        for x1, y1, x2, y2 in points:
            sx1 = x1 * scale + offset_x
            sy1 = y1 * scale + offset_y
            sx2 = x2 * scale + offset_x
            sy2 = y2 * scale + offset_y
            canvas.create_line(
                sx1,
                sy1,
                sx2,
                sy2,
                fill=spec.style.color,
                width=spec.style.thickness,
                dash=dash_pattern,
            )

        return len(points)


class FractalApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("ЛР №2 — Конструктивно-продукционная модель фракталов")
        self.root.geometry("1020x680")

        self.reader = OntologyReader()
        self.derivation_engine = ChainDerivationEngine()
        self.renderer = CanvasFractalRenderer()

        self.specs: list[FractalSpec] = list(self.reader.DEFAULT_SPECS)
        self.current_chain: str = ""

        self._build_ui()
        self._refresh_spec_selector()
        self._set_status(
            "Загружены встроенные примеры экземпляров. "
            "Можно выбрать .owl/.rdf/.owx файл или сразу построить фрактал.",
            ok=True,
        )

    def _build_ui(self):
        top_frame = ttk.Frame(self.root, padding=10)
        top_frame.pack(fill=tk.X)

        ttk.Button(
            top_frame,
            text="1. Загрузить онтологию (.owl/.rdf/.owx)",
            command=self.on_load_file,
        ).pack(side=tk.LEFT, padx=(0, 8))

        ttk.Label(top_frame, text="2. Экземпляр фрактала:").pack(
            side=tk.LEFT, padx=(0, 4)
        )
        self.spec_combo = ttk.Combobox(top_frame, state="readonly", width=30)
        self.spec_combo.pack(side=tk.LEFT, padx=(0, 8))
        self.spec_combo.bind("<<ComboboxSelected>>", lambda _e: self.on_select_spec())

        ttk.Button(
            top_frame, text="3. Вывести цепочку", command=self.on_derive_chain
        ).pack(side=tk.LEFT, padx=(0, 6))

        ttk.Button(
            top_frame, text="4. Построить на канве", command=self.on_draw_fractal
        ).pack(side=tk.LEFT)

        main_pane = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main_pane.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 6))

        left_panel = ttk.Frame(main_pane, padding=6, width=320)
        main_pane.add(left_panel, weight=1)

        ttk.Label(left_panel, text="Параметры выбранного экземпляра:").pack(anchor=tk.W)
        self.info_text = tk.Text(left_panel, height=10, width=38, state=tk.DISABLED)
        self.info_text.pack(fill=tk.X, pady=(4, 10))

        ttk.Label(left_panel, text="Выведенная цепочка символов:").pack(anchor=tk.W)
        self.chain_text = tk.Text(left_panel, height=16, width=38, wrap=tk.CHAR)
        self.chain_text.pack(fill=tk.BOTH, expand=True, pady=(4, 0))

        right_panel = ttk.Frame(main_pane, padding=6)
        main_pane.add(right_panel, weight=3)

        ttk.Label(right_panel, text="Графическое представление (канва):").pack(
            anchor=tk.W
        )
        self.canvas = tk.Canvas(
            right_panel, bg="white", highlightthickness=1, highlightbackground="#cbd5e1"
        )
        self.canvas.pack(fill=tk.BOTH, expand=True, pady=(4, 0))

        status_frame = ttk.Frame(self.root, padding=(10, 4, 10, 8))
        status_frame.pack(fill=tk.X)
        self.status_label = ttk.Label(
            status_frame, text="", font=("TkDefaultFont", 10, "bold")
        )
        self.status_label.pack(anchor=tk.W)

    def _set_status(self, message: str, ok: bool = True):
        self.status_label.config(
            text=f"{'УСПЕХ: ' if ok else 'ОШИБКА: '}{message}",
            foreground="#15803d" if ok else "#b91c1c",
        )

    def _refresh_spec_selector(self):
        names = [s.name for s in self.specs]
        self.spec_combo["values"] = names
        if names:
            self.spec_combo.current(0)
            self.on_select_spec()

    def _get_selected_spec(self) -> FractalSpec:
        idx = self.spec_combo.current()
        if idx < 0 or idx >= len(self.specs):
            raise OntologyError("Не выбран экземпляр фрактала.")
        return self.specs[idx]

    def on_load_file(self):
        filepath = filedialog.askopenfilename(
            title="Выберите файл онтологии",
            filetypes=[
                ("OWL / RDF / OWX files", "*.owl *.rdf *.owx *.xml"),
                ("All files", "*.*"),
            ],
        )
        if not filepath:
            return

        try:
            loaded = self.reader.load_from_file(filepath)
            self.specs = loaded
            self.current_chain = ""
            self.chain_text.delete("1.0", tk.END)
            self.canvas.delete("all")
            self._refresh_spec_selector()
            self._set_status(
                f"Файл загружен ({filepath}). Найдено экземпляров: {len(self.specs)}.",
                ok=True,
            )
        except OntologyError as exc:
            self._set_status(str(exc), ok=False)
            messagebox.showwarning("Ошибка загрузки онтологии", str(exc))
        except Exception as exc:
            self._set_status(f"Непредвиденная ошибка: {exc}", ok=False)

    def on_select_spec(self):
        try:
            spec = self._get_selected_spec()
            self.current_chain = ""
            self.chain_text.delete("1.0", tk.END)
            lines = [
                f"Экземпляр: {spec.name}",
                f"Класс: {spec.fractal_type}",
                f"Аксиома: {spec.axiom}",
                f"Правила: {spec.rules}",
                f"Угол поворота: {spec.angle}°",
                f"Глубина итераций: {spec.iterations}",
                f"Цвет: {spec.style.color}",
                f"Толщина: {spec.style.thickness}",
                f"Тип линии: {spec.style.line_type}",
            ]
            self.info_text.config(state=tk.NORMAL)
            self.info_text.delete("1.0", tk.END)
            self.info_text.insert("1.0", "\n".join(lines))
            self.info_text.config(state=tk.DISABLED)
            self._set_status(f"Выбран экземпляр «{spec.name}».", ok=True)
        except OntologyError as exc:
            self._set_status(str(exc), ok=False)

    def on_derive_chain(self):
        try:
            spec = self._get_selected_spec()
            chain = self.derivation_engine.derive_full_chain(spec)
            self.current_chain = chain

            self.chain_text.delete("1.0", tk.END)
            preview = (
                chain
                if len(chain) <= 20_000
                else chain[:20_000] + "\n... [обрезано для отображения]"
            )
            self.chain_text.insert("1.0", preview)

            self._set_status(
                f"Полное выведение для «{spec.name}» выполнено. Длина цепочки: {len(chain)} символов.",
                ok=True,
            )
        except OntologyError as exc:
            self._set_status(str(exc), ok=False)
            messagebox.showerror("Ошибка выведения", str(exc))
        except Exception as exc:
            self._set_status(f"Непредвиденная ошибка при выведении: {exc}", ok=False)

    def on_draw_fractal(self):
        try:
            spec = self._get_selected_spec()
            if not self.current_chain:
                self.current_chain = self.derivation_engine.derive_full_chain(spec)
                self.chain_text.delete("1.0", tk.END)
                self.chain_text.insert("1.0", self.current_chain[:20_000])

            seg_count = self.renderer.render(self.canvas, spec, self.current_chain)
            self._set_status(
                f"Фрактал «{spec.name}» построен на канве (отрезков: {seg_count}).",
                ok=True,
            )
        except OntologyError as exc:
            self._set_status(str(exc), ok=False)
            messagebox.showerror("Ошибка отрисовки", str(exc))
        except Exception as exc:
            self._set_status(f"Непредвиденная ошибка при отрисовке: {exc}", ok=False)


if __name__ == "__main__":
    root = tk.Tk()
    app = FractalApp(root)
    root.mainloop()
