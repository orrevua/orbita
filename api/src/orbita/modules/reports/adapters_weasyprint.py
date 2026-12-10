"""Adapter de PDF com WeasyPrint."""


class WeasyPrintRenderer:
    def render(self, html: str) -> bytes:
        from weasyprint import HTML  # import tardio: carregar fontes custa caro

        return bytes(HTML(string=html).write_pdf())
