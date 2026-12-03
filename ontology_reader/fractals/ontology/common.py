"""Спільні помічники для парсерів онтологій."""
import xml.etree.ElementTree as ET

from ..models import VisualStyle

MAX_ITERATIONS = 12  # захист від зависання на завеликій глибині
TK_COLORS = {"red", "green", "blue", "orange", "cyan", "black", "purple", "yellow"}


def local_name(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


def clean(text: str) -> str:
    return (text or "").strip().strip('"').strip("'").strip()


def parse_int(vals: list[str] | None, default: int) -> int:
    if not vals:
        return default
    try:
        return max(0, min(int(float(vals[0])), MAX_ITERATIONS))
    except ValueError:
        return default


def parse_float(vals: list[str] | None, default: float) -> float:
    if not vals:
        return default
    try:
        return float(vals[0])
    except ValueError:
        return default


def normalize_color(raw: str) -> str:
    cleaned = clean(raw)
    if cleaned.startswith("#") and len(cleaned) in (4, 7):
        return cleaned
    if cleaned.lower() in TK_COLORS:
        return cleaned.lower()
    return "#1f6feb"


def build_style(props: dict[str, list[str]]) -> VisualStyle:
    color = (props.get("color") or ["#1f6feb"])[0]
    thickness = parse_float(props.get("thickness"), 1.5)
    line_type = (props.get("lineType") or ["solid"])[0]
    return VisualStyle(
        color=normalize_color(color),
        thickness=max(0.5, min(thickness, 10.0)),
        line_type="dashed" if "dash" in line_type.lower() else "solid",
    )


def is_owlxml(root: ET.Element) -> bool:
    return local_name(root.tag) == "Ontology"
