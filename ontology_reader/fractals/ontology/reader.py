import xml.etree.ElementTree as ET

from ..models import FractalSpec, OntologyError
from . import owlxml, rdfxml
from .common import is_owlxml

SUPPORTED = (".owl", ".rdf", ".owx", ".xml")


class OntologyReader:
    """Читає .owl / .rdf / .owx і повертає описи фракталів."""

    def load_from_file(self, filepath: str) -> list[FractalSpec]:
        if not filepath.lower().endswith(SUPPORTED):
            raise OntologyError("Непідтримуваний формат файлу. Виберіть .owl, .rdf або .owx.")

        try:
            root = ET.parse(filepath).getroot()
        except ET.ParseError as exc:
            raise OntologyError(f"Помилка розбору XML/OWL-файлу: {exc}") from exc
        except OSError as exc:
            raise OntologyError(f"Не вдалося відкрити файл: {exc}") from exc

        parser = owlxml if is_owlxml(root) else rdfxml
        specs = parser.extract_specs(root)
        if not specs:
            raise OntologyError(
                "У файлі не знайдено готових описів фракталів із правилами/ітераціями. "
                "Перевірте властивості індивідів в онтології."
            )
        return specs
