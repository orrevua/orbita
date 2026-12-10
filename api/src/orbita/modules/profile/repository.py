from datetime import date

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from orbita.core.db import new_uuid_str
from orbita.modules.profile.models import LifeStageHistory, Profile


class ProfileRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get(self, user_id: str) -> Profile | None:
        result = await self.db.execute(select(Profile).where(Profile.user_id == user_id))
        return result.scalar_one_or_none()

    async def get_or_create(self, user_id: str) -> Profile:
        profile = await self.get(user_id)
        if profile is None:
            profile = Profile(user_id=user_id)
            self.db.add(profile)
            await self.db.flush()
        return profile

    async def open_life_stage(self, user_id: str, life_stage: str, started_at: date) -> None:
        self.db.add(
            LifeStageHistory(
                id=new_uuid_str(), user_id=user_id, life_stage=life_stage, started_at=started_at
            )
        )
        await self.db.flush()

    async def close_open_life_stage(self, user_id: str, ended_at: date) -> None:
        result = await self.db.execute(
            select(LifeStageHistory).where(
                LifeStageHistory.user_id == user_id, LifeStageHistory.ended_at.is_(None)
            )
        )
        for row in result.scalars().all():
            row.ended_at = ended_at
        await self.db.flush()

    async def list_life_stage_history(self, user_id: str) -> list[LifeStageHistory]:
        result = await self.db.execute(
            select(LifeStageHistory)
            .where(LifeStageHistory.user_id == user_id)
            .order_by(LifeStageHistory.started_at.asc(), LifeStageHistory.created_at.asc())
        )
        return list(result.scalars().all())
