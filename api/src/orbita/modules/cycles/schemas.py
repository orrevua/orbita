"""Contrato HTTP do módulo cycles."""

from datetime import date
from typing import Literal

from pydantic import BaseModel

Confidence = Literal["low", "medium", "high"]
Phase = Literal["menstrual", "follicular", "ovulatory", "luteal"]


class PredictionOut(BaseModel):
    """Previsão sem fertilidade. Com o módulo desligado é esta que vai na resposta."""

    next_period_start: date
    next_period_end: date
    confidence: Confidence


class FertilityPredictionOut(PredictionOut):
    """Só existe com `fertility_enabled`: os campos nem chegam ao cliente sem isso."""

    ovulation_date: date
    ovulation_margin_days: int
    fertile_window_start: date
    fertile_window_end: date


class CycleStatsOut(BaseModel):
    cycle_length_days: int
    period_length_days: int
    completed_cycles: int
    stdev_days: float | None
    is_regular: bool | None
    confidence: Confidence
    out_of_typical_range: bool


class PhaseOut(BaseModel):
    phase: Phase
    cycle_day: int


class TodayOut(BaseModel):
    """Tela "Hoje", já adaptada à etapa da vida."""

    date: date
    life_stage: str | None
    focus: str
    cycle_day: int | None
    phase: PhaseOut | None
    stats: CycleStatsOut | None
    prediction: FertilityPredictionOut | PredictionOut | None
    months_since_last_period: int | None
    has_log_today: bool
    notices: list[str]
    show_medical_disclaimer: bool


class CalendarDayOut(BaseModel):
    date: date
    in_period: bool
    predicted_period: bool
    has_log: bool
    bleeding: str | None
    pain_level: int | None
    phase: Phase | None
    fertile: bool | None = None


class CalendarOut(BaseModel):
    month: str
    days: list[CalendarDayOut]
    shows_phases: bool
    shows_fertility: bool
    show_medical_disclaimer: bool
