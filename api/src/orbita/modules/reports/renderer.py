"""Monta o HTML do relatório a partir do template Jinja2."""

from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from orbita.modules.reports.schemas import ReportContentOut

TEMPLATES = Path(__file__).parent / "templates"

LIFE_STAGE_LABELS = {
    "first_cycles": "Primeiras menstruações",
    "cycling": "Vida com ciclo menstrual",
    "hormonal_contraception": "Uso de método hormonal",
    "perimenopause": "Perimenopausa",
    "menopause": "Menopausa e depois",
    "other": "Outra situação",
}
CONTRACEPTION_LABELS = {
    "none": "Nenhum",
    "pill": "Pílula",
    "ring": "Anel",
    "patch": "Adesivo",
    "injection": "Injeção",
    "implant": "Implante",
    "iud_hormonal": "DIU hormonal",
    "iud_copper": "DIU de cobre",
    "condom": "Camisinha",
    "other": "Outro",
}
PHASE_LABELS = {
    "menstrual": "Menstrual",
    "follicular": "Folicular",
    "ovulatory": "Ovulatória",
    "luteal": "Lútea",
}
CONFIDENCE_LABELS = {"low": "margem larga", "medium": "margem média", "high": "margem estreita"}

_environment = Environment(
    loader=FileSystemLoader(TEMPLATES), autoescape=select_autoescape(["html"])
)


def render_html(content: ReportContentOut) -> str:
    regularity = (
        "—"
        if content.cycle_regular is None
        else ("regular" if content.cycle_regular else "irregular")
    )
    return _environment.get_template("report.html").render(
        content=content,
        life_stage_label=LIFE_STAGE_LABELS.get(content.life_stage or "", "—"),
        contraception_label=CONTRACEPTION_LABELS.get(content.contraception or "", "—"),
        phase_labels=PHASE_LABELS,
        regularity_label=regularity,
        confidence_label=CONFIDENCE_LABELS.get(content.cycle_confidence, ""),
    )
