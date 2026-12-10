"""Contrato HTTP do módulo insights."""

from datetime import date

from pydantic import BaseModel

from orbita.modules.cycles.schemas import CycleStatsOut


class PainPoint(BaseModel):
    date: date
    level: int


class LabeledCount(BaseModel):
    slug: str
    label_pt: str
    count: int


class SymptomInsight(BaseModel):
    slug: str
    label_pt: str
    days: int
    average_intensity: float


class PhasePain(BaseModel):
    phase: str
    average_level: float
    days: int


class PhaseSymptom(BaseModel):
    phase: str
    slug: str
    label_pt: str
    days: int


class InsightsOut(BaseModel):
    period_start: date
    period_end: date
    days_logged: int
    cycle: CycleStatsOut
    days_with_pain: int
    average_pain: float | None
    max_pain: int | None
    pain_by_location: list[LabeledCount]
    pain_curve: list[PainPoint]
    symptoms: list[SymptomInsight]
    moods: list[LabeledCount]
    advanced_available: bool
    pain_by_phase: list[PhasePain] | None
    symptoms_by_phase: list[PhaseSymptom] | None
    show_medical_disclaimer: bool
