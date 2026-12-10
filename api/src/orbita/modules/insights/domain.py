"""Agregações puras de insights: dor, sintomas e padrões por fase do ciclo."""

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import date

MIN_DAYS_FOR_PHASE_PATTERN = 3
TOP_SYMPTOMS_IN_BASIC_REPORT = 3


@dataclass(frozen=True, slots=True)
class LogPoint:
    """O que os insights precisam de um registro diário."""

    date: date
    bleeding: str | None
    pain_level: int | None
    energy: int | None
    mood: str | None
    symptoms: list[tuple[str, int]] = field(default_factory=list)  # (slug, intensidade)
    pain_locations: list[str] = field(default_factory=list)
    medications: list[str] = field(default_factory=list)


@dataclass(frozen=True, slots=True)
class PainSummary:
    days_logged: int
    days_with_pain: int
    average_level: float | None
    max_level: int | None
    by_location: list[tuple[str, int]]
    curve: list[tuple[date, int]]


@dataclass(frozen=True, slots=True)
class SymptomSummary:
    slug: str
    days: int
    average_intensity: float


def pain_summary(logs: list[LogPoint]) -> PainSummary:
    with_pain = [log for log in logs if log.pain_level is not None and log.pain_level > 0]
    levels = [log.pain_level for log in with_pain if log.pain_level is not None]
    locations = Counter(location for log in with_pain for location in log.pain_locations)
    return PainSummary(
        days_logged=len(logs),
        days_with_pain=len(with_pain),
        average_level=round(sum(levels) / len(levels), 1) if levels else None,
        max_level=max(levels) if levels else None,
        by_location=locations.most_common(),
        curve=[(log.date, log.pain_level) for log in logs if log.pain_level is not None],
    )


def symptom_summaries(logs: list[LogPoint]) -> list[SymptomSummary]:
    days: Counter[str] = Counter()
    intensity: defaultdict[str, list[int]] = defaultdict(list)
    for log in logs:
        for slug, value in log.symptoms:
            days[slug] += 1
            intensity[slug].append(value)
    return sorted(
        (
            SymptomSummary(
                slug=slug,
                days=count,
                average_intensity=round(sum(intensity[slug]) / len(intensity[slug]), 1),
            )
            for slug, count in days.items()
        ),
        key=lambda item: (-item.days, item.slug),
    )


def top_symptoms(logs: list[LogPoint], limit: int = TOP_SYMPTOMS_IN_BASIC_REPORT) -> list[str]:
    return [summary.slug for summary in symptom_summaries(logs)[:limit]]


def pain_by_phase(logs: list[LogPoint], phases: dict[date, str]) -> list[tuple[str, float, int]]:
    """(fase, dor média, dias). Só fases com dias suficientes para dizer algo."""
    buckets: defaultdict[str, list[int]] = defaultdict(list)
    for log in logs:
        phase = phases.get(log.date)
        if phase and log.pain_level is not None:
            buckets[phase].append(log.pain_level)
    return [
        (phase, round(sum(values) / len(values), 1), len(values))
        for phase, values in buckets.items()
        if len(values) >= MIN_DAYS_FOR_PHASE_PATTERN
    ]


def symptoms_by_phase(logs: list[LogPoint], phases: dict[date, str]) -> list[tuple[str, str, int]]:
    """(fase, sintoma, dias), do mais frequente para o menos."""
    counter: Counter[tuple[str, str]] = Counter()
    for log in logs:
        phase = phases.get(log.date)
        if not phase:
            continue
        for slug, _intensity in log.symptoms:
            counter[(phase, slug)] += 1
    return [
        (phase, slug, count)
        for (phase, slug), count in counter.most_common()
        if count >= MIN_DAYS_FOR_PHASE_PATTERN
    ]


def mood_distribution(logs: list[LogPoint]) -> list[tuple[str, int]]:
    moods = [log.mood for log in logs if log.mood is not None]
    return Counter(moods).most_common()


def medications_used(logs: list[LogPoint]) -> list[tuple[str, int]]:
    return Counter(name for log in logs for name in log.medications).most_common()
