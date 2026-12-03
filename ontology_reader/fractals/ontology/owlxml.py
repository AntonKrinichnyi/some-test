"""Розбір OWL/XML (.owx, експорт WebProtege): IRI непрозорі, назви — в rdfs:label."""
import xml.etree.ElementTree as ET

from ..models import FractalSpec
from ..presets import lsystem_for
from .common import build_style, clean, local_name, parse_float, parse_int


def _iri(el: ET.Element) -> str:
    return el.attrib.get("IRI") or el.attrib.get("abbreviatedIRI") or ""


def extract_specs(root: ET.Element) -> list[FractalSpec]:
    labels: dict[str, str] = {}
    parents: dict[str, list[str]] = {}
    types: dict[str, list[str]] = {}
    data: dict[str, dict[str, list[str]]] = {}
    links: dict[str, dict[str, list[str]]] = {}

    for el in root:
        tag, kids = local_name(el.tag), list(el)
        if tag == "AnnotationAssertion" and len(kids) >= 3:
            if _iri(kids[0]) == "rdfs:label" and local_name(kids[1].tag) == "IRI":
                labels[(kids[1].text or "").strip()] = clean(kids[2].text or "")
        elif tag == "SubClassOf" and len(kids) == 2:
            parents.setdefault(_iri(kids[0]), []).append(_iri(kids[1]))
        elif tag == "ClassAssertion" and len(kids) == 2:
            types.setdefault(_iri(kids[1]), []).append(_iri(kids[0]))
        elif tag == "DataPropertyAssertion" and len(kids) == 3:
            data.setdefault(_iri(kids[1]), {}).setdefault(_iri(kids[0]), []).append(
                clean(kids[2].text or "")
            )
        elif tag == "ObjectPropertyAssertion" and len(kids) == 3:
            links.setdefault(_iri(kids[1]), {}).setdefault(_iri(kids[0]), []).append(
                _iri(kids[2])
            )

    def lbl(iri: str) -> str:
        return labels.get(iri, iri.split("#")[-1].split("/")[-1])

    def ancestors(cls: str) -> set[str]:
        seen: set[str] = set()
        stack = [cls]
        while stack:
            c = stack.pop()
            if c not in seen:
                seen.add(c)
                stack.extend(parents.get(c, []))
        return seen

    def props_of(ind: str) -> dict[str, list[str]]:
        return {lbl(p): v for p, v in data.get(ind, {}).items()}

    found: list[FractalSpec] = []
    for ind, cls_list in types.items():
        if "Fractal" not in {lbl(a) for c in cls_list for a in ancestors(c)}:
            continue

        name = lbl(ind)
        cls_name = next((lbl(c) for c in cls_list if lbl(c) != "Fractal"), "")

        style_props: dict[str, list[str]] = {}
        for p, targets in links.get(ind, {}).items():
            if lbl(p) == "hasStyle" and targets:
                style_props = props_of(targets[0])
                break
        props = {**style_props, **props_of(ind)}

        lsys = lsystem_for(cls_name + name)
        found.append(FractalSpec(
            name=name,
            fractal_type=lsys["fractal_type"],
            axiom=lsys["axiom"],
            rules=dict(lsys["rules"]),
            angle=parse_float(props.get("turnAngle") or props.get("angle"), lsys["angle"]),
            iterations=parse_int(props.get("iterationDepth"), 3),
            style=build_style(props),
        ))

    found.sort(key=lambda sp: sp.name)
    return found
