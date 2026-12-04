import math
import tkinter as tk

from .models import FractalSpec, OntologyError


class CanvasFractalRenderer:
    """
    Малює виведений ланцюжок на tk.Canvas.
      F, G -> крок уперед із відрізком;  + -> ліворуч;  - -> праворуч;
      X, Y -> допоміжні символи (не малюють).
    """

    PAD = 40.0

    def render(self, canvas: tk.Canvas, spec: FractalSpec, chain: str) -> int:
        canvas.delete("fractal")
        width = max(canvas.winfo_width(), 400)
        height = max(canvas.winfo_height(), 300)

        if not chain:
            raise OntologyError("Порожній ланцюжок символів — нічого малювати.")

        segments, bounds = self._trace(chain, spec.angle)
        if not segments:
            raise OntologyError("У ланцюжку немає команд малювання ('F' або 'G').")

        min_x, max_x, min_y, max_y = bounds
        span_x = max(max_x - min_x, 1e-6)
        span_y = max(max_y - min_y, 1e-6)
        scale = min((width - 2 * self.PAD) / span_x, (height - 2 * self.PAD) / span_y)
        off_x = (width - span_x * scale) / 2.0 - min_x * scale
        off_y = (height - span_y * scale) / 2.0 - min_y * scale

        dash = (6, 4) if spec.style.line_type == "dashed" else None
        for x1, y1, x2, y2 in segments:
            canvas.create_line(
                x1 * scale + off_x, y1 * scale + off_y,
                x2 * scale + off_x, y2 * scale + off_y,
                fill=spec.style.color, width=spec.style.thickness,
                dash=dash, capstyle=tk.ROUND, tags="fractal",
            )
        return len(segments)

    @staticmethod
    def _trace(chain: str, angle: float):
        step = 10.0
        x = y = heading = 0.0
        min_x = max_x = min_y = max_y = 0.0
        segments: list[tuple[float, float, float, float]] = []
        for ch in chain:
            if ch in ("F", "G"):
                rad = math.radians(heading)
                nx, ny = x + step * math.cos(rad), y + step * math.sin(rad)
                segments.append((x, y, nx, ny))
                x, y = nx, ny
                min_x, max_x = min(min_x, x), max(max_x, x)
                min_y, max_y = min(min_y, y), max(max_y, y)
            elif ch == "+":
                heading -= angle
            elif ch == "-":
                heading += angle
        return segments, (min_x, max_x, min_y, max_y)
