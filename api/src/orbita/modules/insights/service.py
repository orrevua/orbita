"""Casos de uso de insights. Os números avançados ficam atrás de entitlement."""

from datetime import date

from sqlalchemy.ext.asyncio import AsyncSession

from orbita.modules.billing.service import BillingService
from orbita.modules.cycles.service import CyclesService
from orbita.modules.insights import domain
from orbita.modules.insights.schemas import (
    InsightsOut,
    LabeledCount,
    PainPoint,
    PhasePain,
    PhaseSymptom,
    SymptomInsight,
)
from orbita.modules.tracking.service import TrackingService

MOOD_LABELS = {
    "calma": "Tranquila",
    "animada": "Animada",
    "irritada": "Irritada",
    "triste": "Triste",
    "ansiosa": "Ansiosa",
    "oscilante": "Oscilante",
}


class InsightsService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.tracking = TrackingService(db)
        self.cycles = CyclesService(db)
        self.billing = BillingService(db)

    async def log_points(self, user_id: str, start: date, end: date) -> list[domain.LogPoint]:
        logs = await self.tracking.list_logs(user_id, start, end)
        return [
            domain.LogPoint(
                date=log.date,
                bleeding=log.bleeding,
                pain_level=log.pain_level,
                energy=log.energy,
                mood=log.mood,
                symptoms=[(s.slug, s.intensity) for s in log.symptoms],
                pain_locations=log.pain_locations,
                medications=[m.name for m in log.medications],
            )
            for log in logs
        ]

    async def labels(self) -> tuple[dict[str, str], dict[str, str]]:
        symptoms = {s.slug: s.label_pt for s in await self.tracking.list_symptoms(None)}
        locations = {p.slug: p.label_pt for p in await self.tracking.list_pain_locations()}
        return symptoms, locations

    async def get(self, user_id: str, start: date, end: date) -> InsightsOut:
        logs = await self.log_points(user_id, start, end)
        symptom_labels, location_labels = await self.labels()
        pain = domain.pain_summary(logs)
        stats = await self.cycles.stats_for(user_id)
        advanced = await self.billing.has_advanced_insights(user_id)

        phases = await self.cycles.phases_by_date(user_id, start, end) if advanced else {}

        return InsightsOut(
            period_start=start,
            period_end=end,
            days_logged=pain.days_logged,
            cycle=stats,
            days_with_pain=pain.days_with_pain,
            average_pain=pain.average_level,
            max_pain=pain.max_level,
            pain_by_location=[
                LabeledCount(slug=slug, label_pt=location_labels.get(slug, slug), count=count)
                for slug, count in pain.by_location
            ],
            pain_curve=[PainPoint(date=day, level=level) for day, level in pain.curve],
            symptoms=[
                SymptomInsight(
                    slug=item.slug,
                    label_pt=symptom_labels.get(item.slug, item.slug),
                    days=item.days,
                    average_intensity=item.average_intensity,
                )
                for item in domain.symptom_summaries(logs)
            ],
            moods=[
                LabeledCount(slug=mood, label_pt=MOOD_LABELS.get(mood, mood), count=count)
                for mood, count in domain.mood_distribution(logs)
            ],
            advanced_available=advanced,
            pain_by_phase=(
                [
                    PhasePain(phase=phase, average_level=level, days=days)
                    for phase, level, days in domain.pain_by_phase(logs, phases)
                ]
                if advanced
                else None
            ),
            symptoms_by_phase=(
                [
                    PhaseSymptom(
                        phase=phase,
                        slug=slug,
                        label_pt=symptom_labels.get(slug, slug),
                        days=days,
                    )
                    for phase, slug, days in domain.symptoms_by_phase(logs, phases)
                ]
                if advanced
                else None
            ),
            show_medical_disclaimer=True,
        )
