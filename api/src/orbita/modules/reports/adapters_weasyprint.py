"""Adapter de PDF com WeasyPrint."""

import logging

from orbita.core.errors import ServiceUnavailable

logger = logging.getLogger("orbita.reports")


class WeasyPrintRenderer:
    def render(self, html: str) -> bytes:
        # Import tardio: carregar fontes custa caro, e o resto da API não
        # depende das libs de render (Pango/Cairo), que faltam em muita máquina.
        try:
            from weasyprint import HTML
        except (ImportError, OSError) as error:
            logger.error("weasyprint indisponível: %s", error)
            raise ServiceUnavailable(
                "A geração de PDF não está disponível neste servidor.",
                code="pdf_indisponivel",
            ) from error

        try:
            return bytes(HTML(string=html).write_pdf())
        except OSError as error:  # fonte ou lib de render faltando
            logger.error("falha ao gerar PDF: %s", error)
            raise ServiceUnavailable(
                "Não conseguimos gerar o PDF agora.", code="pdf_falhou"
            ) from error
