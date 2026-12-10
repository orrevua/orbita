"""Banco do módulo tracking. Toda query recebe user_id e filtra por ele."""

from datetime import date

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from orbita.modules.tracking.models import (
    DailyLog,
    DailyLogMedication,
    DailyLogPainLocation,
    DailyLogSymptom,
    PainLocation,
    Period,
    Symptom,
)


class TrackingRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    # --- registros diários -------------------------------------------------

    async def get_log(self, user_id: str, day: date) -> DailyLog | None:
        result = await self.db.execute(
            select(DailyLog).where(
                DailyLog.user_id == user_id,
                DailyLog.date == day,
                DailyLog.deleted_at.is_(None),
            )
        )
        return result.scalar_one_or_none()

    async def get_log_by_id(self, user_id: str, log_id: str) -> DailyLog | None:
        result = await self.db.execute(
            select(DailyLog).where(DailyLog.user_id == user_id, DailyLog.id == log_id)
        )
        return result.scalar_one_or_none()

    async def list_logs(self, user_id: str, start: date, end: date) -> list[DailyLog]:
        result = await self.db.execute(
            select(DailyLog)
            .where(
                DailyLog.user_id == user_id,
                DailyLog.date >= start,
                DailyLog.date <= end,
                DailyLog.deleted_at.is_(None),
            )
            .order_by(DailyLog.date.asc())
        )
        return list(result.scalars().all())

    async def add_log(self, log: DailyLog) -> DailyLog:
        self.db.add(log)
        await self.db.flush()
        return log

    async def delete_log(self, user_id: str, log_id: str) -> None:
        log = await self.get_log_by_id(user_id, log_id)
        if log is not None:
            await self.db.delete(log)
            await self.db.flush()

    # --- filhos do registro ------------------------------------------------

    async def clear_log_children(self, log_id: str) -> None:
        for model in (DailyLogSymptom, DailyLogPainLocation, DailyLogMedication):
            await self.db.execute(delete(model).where(model.daily_log_id == log_id))

    async def add_children(
        self,
        rows: list[DailyLogSymptom] | list[DailyLogPainLocation] | list[DailyLogMedication],
    ) -> None:
        self.db.add_all(rows)
        await self.db.flush()

    async def symptoms_of_logs(self, log_ids: list[str]) -> list[tuple[str, str, int]]:
        """(daily_log_id, slug, intensity) dos registros informados."""
        if not log_ids:
            return []
        result = await self.db.execute(
            select(DailyLogSymptom.daily_log_id, Symptom.slug, DailyLogSymptom.intensity)
            .join(Symptom, Symptom.id == DailyLogSymptom.symptom_id)
            .where(DailyLogSymptom.daily_log_id.in_(log_ids))
        )
        return [(row[0], row[1], row[2]) for row in result.all()]

    async def pain_locations_of_logs(self, log_ids: list[str]) -> list[tuple[str, str]]:
        if not log_ids:
            return []
        result = await self.db.execute(
            select(DailyLogPainLocation.daily_log_id, PainLocation.slug)
            .join(PainLocation, PainLocation.id == DailyLogPainLocation.pain_location_id)
            .where(DailyLogPainLocation.daily_log_id.in_(log_ids))
        )
        return [(row[0], row[1]) for row in result.all()]

    async def medications_of_logs(self, log_ids: list[str]) -> list[tuple[str, str, str | None]]:
        if not log_ids:
            return []
        result = await self.db.execute(
            select(
                DailyLogMedication.daily_log_id, DailyLogMedication.name, DailyLogMedication.note
            ).where(DailyLogMedication.daily_log_id.in_(log_ids))
        )
        return [(row[0], row[1], row[2]) for row in result.all()]

    # --- períodos ----------------------------------------------------------

    async def list_periods(self, user_id: str) -> list[Period]:
        result = await self.db.execute(
            select(Period)
            .where(Period.user_id == user_id, Period.deleted_at.is_(None))
            .order_by(Period.start_date.asc())
        )
        return list(result.scalars().all())

    async def get_period(self, user_id: str, period_id: str) -> Period | None:
        result = await self.db.execute(
            select(Period).where(Period.user_id == user_id, Period.id == period_id)
        )
        return result.scalar_one_or_none()

    async def add_period(self, period: Period) -> Period:
        self.db.add(period)
        await self.db.flush()
        return period

    async def delete_period(self, user_id: str, period_id: str) -> None:
        period = await self.get_period(user_id, period_id)
        if period is not None:
            await self.db.delete(period)
            await self.db.flush()

    # --- catálogos ---------------------------------------------------------

    async def list_symptoms(self, life_stage: str | None) -> list[Symptom]:
        query = select(Symptom).where(Symptom.active.is_(True))
        if life_stage:
            query = query.where(Symptom.life_stages.any(life_stage))  # type: ignore[arg-type]
        result = await self.db.execute(query.order_by(Symptom.sort_order, Symptom.label_pt))
        return list(result.scalars().all())

    async def list_pain_locations(self) -> list[PainLocation]:
        result = await self.db.execute(
            select(PainLocation)
            .where(PainLocation.active.is_(True))
            .order_by(PainLocation.sort_order, PainLocation.label_pt)
        )
        return list(result.scalars().all())

    async def symptom_ids_by_slug(self, slugs: list[str]) -> dict[str, str]:
        if not slugs:
            return {}
        result = await self.db.execute(select(Symptom).where(Symptom.slug.in_(slugs)))
        return {row.slug: row.id for row in result.scalars().all()}

    async def pain_location_ids_by_slug(self, slugs: list[str]) -> dict[str, str]:
        if not slugs:
            return {}
        result = await self.db.execute(select(PainLocation).where(PainLocation.slug.in_(slugs)))
        return {row.slug: row.id for row in result.scalars().all()}
