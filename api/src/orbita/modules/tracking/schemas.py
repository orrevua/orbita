"""Contrato HTTP do módulo tracking."""

from datetime import date
from typing import Literal

from pydantic import BaseModel, Field

Bleeding = Literal["none", "spotting", "light", "medium", "heavy"]
Mood = Literal["calma", "animada", "irritada", "triste", "ansiosa", "oscilante"]

PAIN_MIN = 0
PAIN_MAX = 10


class SymptomOut(BaseModel):
    slug: str
    label_pt: str
    category: str
    life_stages: list[str]


class PainLocationOut(BaseModel):
    slug: str
    label_pt: str


class LoggedSymptom(BaseModel):
    slug: str
    intensity: int = Field(default=1, ge=1, le=3)


class LoggedMedication(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    note: str | None = Field(default=None, max_length=160)


class DailyLogIn(BaseModel):
    """Upsert do dia. O cliente pode mandar o `id` (UUID v7) para criar offline."""

    id: str | None = Field(default=None, max_length=36)
    bleeding: Bleeding | None = None
    pain_level: int | None = Field(default=None, ge=PAIN_MIN, le=PAIN_MAX)
    pain_locations: list[str] = Field(default_factory=list, max_length=12)
    symptoms: list[LoggedSymptom] = Field(default_factory=list, max_length=30)
    medications: list[LoggedMedication] = Field(default_factory=list, max_length=10)
    mood: Mood | None = None
    energy: int | None = Field(default=None, ge=1, le=5)
    libido: int | None = Field(default=None, ge=1, le=5)
    sleep_hours: float | None = Field(default=None, ge=0, le=24)
    sleep_quality: int | None = Field(default=None, ge=1, le=5)
    notes: str | None = Field(default=None, max_length=2000)


class DailyLogOut(BaseModel):
    id: str
    date: date
    bleeding: Bleeding | None
    pain_level: int | None
    pain_locations: list[str]
    symptoms: list[LoggedSymptom]
    medications: list[LoggedMedication]
    mood: Mood | None
    energy: int | None
    libido: int | None
    sleep_hours: float | None
    sleep_quality: int | None
    notes: str | None


class DailyLogSummary(BaseModel):
    """Versão leve para listas e calendário."""

    date: date
    bleeding: Bleeding | None
    pain_level: int | None
    energy: int | None
    symptom_count: int


class PeriodIn(BaseModel):
    id: str | None = Field(default=None, max_length=36)
    start_date: date
    end_date: date | None = None


class PeriodOut(BaseModel):
    id: str
    start_date: date
    end_date: date | None
