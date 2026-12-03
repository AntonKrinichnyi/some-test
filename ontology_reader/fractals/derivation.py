from .models import FractalSpec, OntologyError

MAX_CHAIN_LENGTH = 250_000


class ChainDerivationEngine:
    """Повне виведення ланцюжка символів за задану кількість ітерацій."""

    def derive_full_chain(self, spec: FractalSpec) -> str:
        if spec.iterations < 0:
            raise OntologyError("Кількість ітерацій не може бути від'ємною.")

        chain = spec.axiom
        for _ in range(spec.iterations):
            chain = "".join(spec.rules.get(ch, ch) for ch in chain)
            if len(chain) > MAX_CHAIN_LENGTH:
                raise OntologyError(
                    f"Ланцюжок символів перевищив ліміт ({MAX_CHAIN_LENGTH:,} символів). "
                    "Зменште глибину ітерацій."
                )
        return chain
