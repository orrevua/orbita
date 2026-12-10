"""Casos de uso do registro diário e dos períodos. Única API pública do módulo."""

from datetime import date

from sqlalchemy.ext.asyncio import AsyncSession

from orbita.core.crypto import decrypt_optional, encrypt_optional
from orbita.core.db import new_uuid_str
from orbita.core.errors import NotFound, ValidationError
from orbita.modules.analytics.service import AnalyticsService
from orbita.modules.tracking.domain import PeriodSpan, period_change_for_bleeding
from orbita.modules.tracking.models import (
    DailyLog,
    DailyLogMedication,
    DailyLogPainLocation,
    DailyLogSymptom,
    Period,
)
from orbita.modules.tracking.repository import TrackingRepository
from orbita.modules.tracking.schemas import (
    DailyLogIn,
    DailyLogOut,
    DailyLogSummary,
    LoggedMedication,
    LoggedSymptom,
    PainLocationOut,
    PeriodIn,
    PeriodOut,
    SymptomOut,
)


class TrackingService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repo = TrackingRepository(db)
        self.analytics = AnalyticsService(db)

    # --- catálogos ---------------------------------------------------------

    async def list_symptoms(self, life_stage: str | None) -> list[SymptomOut]:
        return [
            SymptomOut(
                slug=s.slug, label_pt=s.label_pt, category=s.category, life_stages=s.life_stages
            )
            for s in await self.repo.list_symptoms(life_stage)
        ]

    async def list_pain_locations(self) -> list[PainLocationOut]:
        return [
            PainLocationOut(slug=p.slug, label_pt=p.label_pt)
            for p in await self.repo.list_pain_locations()
        ]

    # --- registro diário ---------------------------------------------------

    async def get_log(self, user_id: str, day: date) -> DailyLogOut | None:
        log = await self.repo.get_log(user_id, day)
        if log is None:
            return None
        return (await self._to_out([log]))[0]

    async def save_log(self, user_id: str, day: date, payload: DailyLogIn) -> DailyLogOut:
        log = await self.repo.get_log(user_id, day)
        if log is None:
            log = await self.repo.add_log(
                DailyLog(id=payload.id or new_uuid_str(), user_id=user_id, date=day)
            )

        log.bleeding = payload.bleeding
        log.pain_level = payload.pain_level
        log.mood = payload.mood
        log.energy = payload.energy
        log.libido = payload.libido
        log.sleep_hours = payload.sleep_hours
        log.sleep_quality = payload.sleep_quality
        log.notes_encrypted = encrypt_optional(payload.notes)

        await self.repo.clear_log_children(log.id)
        await self._save_symptoms(log.id, payload.symptoms)
        await self._save_pain_locations(log.id, payload.pain_locations)
        await self._save_medications(log.id, payload.medications)
        await self._sync_period(user_id, day, payload.bleeding)

        await self.db.flush()
        await self.analytics.record(user_id, "daily_log_saved")
        return (await self._to_out([log]))[0]

    async def list_logs(self, user_id: str, start: date, end: date) -> list[DailyLogOut]:
        if end < start:
            raise ValidationError("A data final precisa vir depois da inicial.")
        return await self._to_out(await self.repo.list_logs(user_id, start, end))

    async def list_log_summaries(
        self, user_id: str, start: date, end: date
    ) -> list[DailyLogSummary]:
        logs = await self.repo.list_logs(user_id, start, end)
        symptom_rows = await self.repo.symptoms_of_logs([log.id for log in logs])
        counts: dict[str, int] = {}
        for log_id, _slug, _intensity in symptom_rows:
            counts[log_id] = counts.get(log_id, 0) + 1
        return [
            DailyLogSummary(
                date=log.date,
                bleeding=log.bleeding,  # type: ignore[arg-type]
                pain_level=log.pain_level,
                energy=log.energy,
                symptom_count=counts.get(log.id, 0),
            )
            for log in logs
        ]

    # --- períodos ----------------------------------------------------------

    async def list_periods(self, user_id: str) -> list[PeriodOut]:
        return [
            PeriodOut(id=p.id, start_date=p.start_date, end_date=p.end_date)
            for p in await self.repo.list_periods(user_id)
        ]

    async def period_spans(self, user_id: str) -> list[PeriodSpan]:
        """Para o módulo cycles: os períodos como o domínio precisa deles."""
        return [
            PeriodSpan(id=p.id, start_date=p.start_date, end_date=p.end_date)
            for p in await self.repo.list_periods(user_id)
        ]

    async def save_period(self, user_id: str, payload: PeriodIn) -> PeriodOut:
        if payload.end_date and payload.end_date < payload.start_date:
            raise ValidationError("O fim da menstruação não pode vir antes do início.")
        period = await self.repo.add_period(
            Period(
                id=payload.id or new_uuid_str(),
                user_id=user_id,
                start_date=payload.start_date,
                end_date=payload.end_date,
            )
        )
        return PeriodOut(id=period.id, start_date=period.start_date, end_date=period.end_date)

    async def update_period(self, user_id: str, period_id: str, payload: PeriodIn) -> PeriodOut:
        period = await self.repo.get_period(user_id, period_id)
        if period is None:
            raise NotFound("Essa menstruação não está no seu histórico.")
        if payload.end_date and payload.end_date < payload.start_date:
            raise ValidationError("O fim da menstruação não pode vir antes do início.")
        period.start_date = payload.start_date
        period.end_date = payload.end_date
        await self.db.flush()
        return PeriodOut(id=period.id, start_date=period.start_date, end_date=period.end_date)

    async def delete_period(self, user_id: str, period_id: str) -> None:
        period = await self.repo.get_period(user_id, period_id)
        if period is None:
            raise NotFound("Essa menstruação não está no seu histórico.")
        await self.repo.delete_period(user_id, period_id)

    # --- internos ----------------------------------------------------------

    async def _sync_period(self, user_id: str, day: date, bleeding: str | None) -> None:
        change = period_change_for_bleeding(day, bleeding, await self.period_spans(user_id))
        if change.action == "create":
            await self.repo.add_period(
                Period(
                    id=new_uuid_str(),
                    user_id=user_id,
                    start_date=change.start_date,
                    end_date=change.end_date,
                )
            )
            return
        if change.action in ("extend_end", "move_start") and change.period_id:
            period = await self.repo.get_period(user_id, change.period_id)
            if period is None:
                return
            if change.action == "extend_end":
                period.end_date = change.end_date
            else:
                period.start_date = change.start_date or period.start_date
            await self.db.flush()

    async def _save_symptoms(self, log_id: str, symptoms: list[LoggedSymptom]) -> None:
        if not symptoms:
            return
        ids = await self.repo.symptom_ids_by_slug([s.slug for s in symptoms])
        rows = [
            DailyLogSymptom(
                id=new_uuid_str(),
                daily_log_id=log_id,
                symptom_id=ids[s.slug],
                intensity=s.intensity,
            )
            for s in symptoms
            if s.slug in ids
        ]
        await self.repo.add_children(rows)

    async def _save_pain_locations(self, log_id: str, slugs: list[str]) -> None:
        if not slugs:
            return
        ids = await self.repo.pain_location_ids_by_slug(slugs)
        rows = [
            DailyLogPainLocation(id=new_uuid_str(), daily_log_id=log_id, pain_location_id=ids[slug])
            for slug in slugs
            if slug in ids
        ]
        await self.repo.add_children(rows)

    async def _save_medications(self, log_id: str, medications: list[LoggedMedication]) -> None:
        if not medications:
            return
        rows = [
            DailyLogMedication(id=new_uuid_str(), daily_log_id=log_id, name=m.name, note=m.note)
            for m in medications
        ]
        await self.repo.add_children(rows)

    async def _to_out(self, logs: list[DailyLog]) -> list[DailyLogOut]:
        log_ids = [log.id for log in logs]
        symptoms: dict[str, list[LoggedSymptom]] = {}
        for log_id, slug, intensity in await self.repo.symptoms_of_logs(log_ids):
            symptoms.setdefault(log_id, []).append(LoggedSymptom(slug=slug, intensity=intensity))
        pains: dict[str, list[str]] = {}
        for log_id, slug in await self.repo.pain_locations_of_logs(log_ids):
            pains.setdefault(log_id, []).append(slug)
        medications: dict[str, list[LoggedMedication]] = {}
        for log_id, name, note in await self.repo.medications_of_logs(log_ids):
            medications.setdefault(log_id, []).append(LoggedMedication(name=name, note=note))

        return [
            DailyLogOut(
                id=log.id,
                date=log.date,
                bleeding=log.bleeding,  # type: ignore[arg-type]
                pain_level=log.pain_level,
                pain_locations=pains.get(log.id, []),
                symptoms=symptoms.get(log.id, []),
                medications=medications.get(log.id, []),
                mood=log.mood,  # type: ignore[arg-type]
                energy=log.energy,
                libido=log.libido,
                sleep_hours=float(log.sleep_hours) if log.sleep_hours is not None else None,
                sleep_quality=log.sleep_quality,
                notes=decrypt_optional(log.notes_encrypted),
            )
            for log in logs
        ]
