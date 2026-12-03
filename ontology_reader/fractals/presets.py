"""Вбудовані L-системи та приклади екземплярів."""
from .models import FractalSpec, VisualStyle

SIERPINSKI = {
    "fractal_type": "SierpinskiTriangleFractal",
    "axiom": "F-G-G",
    "rules": {"F": "F-G+F+G-F", "G": "GG"},
    "angle": 120.0,
}
DRAGON = {
    "fractal_type": "DragonFractal",
    "axiom": "FX",
    "rules": {"X": "X+YF+", "Y": "-FX-Y"},
    "angle": 90.0,
}


def lsystem_for(hint: str) -> dict:
    """Підбирає L-систему за підказкою (назва класу/індивіда)."""
    return DRAGON if "dragon" in hint.lower() else SIERPINSKI


DEFAULT_SPECS: list[FractalSpec] = [
    FractalSpec(name="Sierpinski_Iteration3", iterations=3,
                style=VisualStyle("#1f6feb", 1.5, "solid"), **SIERPINSKI),
    FractalSpec(name="Sierpinski_Iteration4", iterations=4,
                style=VisualStyle("#d97706", 1.2, "dashed"), **SIERPINSKI),
    FractalSpec(name="Dragon_Iteration6", iterations=6,
                style=VisualStyle("#dc2626", 1.5, "solid"), **DRAGON),
]
