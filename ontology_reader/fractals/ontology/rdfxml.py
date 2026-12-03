"""Універсальний розбір RDF/XML (.owl / .rdf)."""
import xml.etree.ElementTree as ET

from ..models import FractalSpec
from ..presets import lsystem_for
from .common import build_style, local_name, parse_float, parse_int

MARKERS = ("iterationDepth", "iterations", "iterationAmount", "hasStyle", "turnAngle", "angle")


def _first_attr(el: ET.Element, names: tuple[str, ...]) -> str:
    for k, v in el.attrib.items():
        if local_name(k) in names:
            return v.split("#")[-1].split("/")[-1]
    return ""


def extract_specs(root: ET.Element) -> list[FractalSpec]:
    found: list[FractalSpec] = []

    for elem in root.iter():
        if local_name(elem.tag) not in ("NamedIndividual", "Description") and not elem.attrib:
            continue

        about = _first_attr(elem, ("about", "ID", "nodeID"))
        props: dict[str, list[str]] = {}
        for child in elem:
            val = (child.text or "").strip() or _first_attr(child, ("resource", "nodeID"))
            if val:
                props.setdefault(local_name(child.tag), []).append(val)

        if (not about and not props) or not any(k in props for k in MARKERS):
            continue

        name = about or f"Fractal_{len(found) + 1}"
        lsys = lsystem_for(" ".join(props.get("type", []) + [name]))
        found.append(FractalSpec(
            name=name,
            fractal_type=lsys["fractal_type"],
            axiom=lsys["axiom"],
            rules=dict(lsys["rules"]),
            angle=parse_float(props.get("turnAngle") or props.get("angle"), lsys["angle"]),
            iterations=parse_int(
                props.get("iterationDepth") or props.get("iterations") or props.get("iterationAmount"),
                3,
            ),
            style=build_style(props),
        ))
    return found
