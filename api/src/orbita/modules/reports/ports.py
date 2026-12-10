"""Port de renderização de PDF: o único detalhe externo do módulo."""

from typing import Protocol


class PdfRenderer(Protocol):
    def render(self, html: str) -> bytes: ...
