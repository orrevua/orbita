"""Contrato HTTP do módulo reports."""

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field

from orbita.modules.insights.schemas import (
    LabeledCount,
    PainPoint,
    PhasePain,
    PhaseSymptom,
    SymptomInsight,
)

ReportKind = Literal["basic", "full"]


class ReportIn(BaseModel):
    kind: ReportKind = "basic"
    period_start: date
    period_end: date
    include_notes: bool = False
    questions: str | None = Field(default=None, max_length=2000)


class ReportSummaryOut(BaseModel):
    id: str
    kind: ReportKind
    period_start: date
    period_end: date
    access: str
    status: str
    created_at: datetime


class PeriodLine(BaseModel):
    start_date: date
    end_date: date | None


class NoteLine(BaseModel):
    date: date
    text: str


class ReportContentOut(BaseModel):
    """Conteúdo montado sob demanda: nada disso fica guardado no banco."""

    id: str
    kind: ReportKind
    status: str
    display_name: str
    period_start: date
    period_end: date
    life_stage: str | None
    contraception: str | None
    days_logged: int
    cycle_length_days: int
    cycle_regular: bool | None
    cycle_confidence: str
    periods: list[PeriodLine]
    top_symptoms: list[str]
    # Daqui para baixo, só no relatório completo.
    days_with_pain: int | None = None
    average_pain: float | None = None
    max_pain: int | None = None
    pain_curve: list[PainPoint] | None = None
    pain_by_location: list[LabeledCount] | None = None
    pain_by_phase: list[PhasePain] | None = None
    symptoms: list[SymptomInsight] | None = None
    symptoms_by_phase: list[PhaseSymptom] | None = None
    medications: list[LabeledCount] | None = None
    notes: list[NoteLine] | None = None
    questions: str | None = None
    medical_disclaimer: str
