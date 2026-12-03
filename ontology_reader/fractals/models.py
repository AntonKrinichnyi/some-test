from dataclasses import dataclass, field


class OntologyError(Exception):
    """Помилка роботи з онтологією або даними фракталу."""


@dataclass
class VisualStyle:
    color: str = "#1f6feb"
    thickness: float = 1.5
    line_type: str = "solid"  # "solid" або "dashed"


@dataclass
class FractalSpec:
    name: str
    fractal_type: str
    axiom: str
    rules: dict[str, str]
    angle: float
    iterations: int
    style: VisualStyle = field(default_factory=VisualStyle)
