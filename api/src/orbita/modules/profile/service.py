"""Casos de uso do perfil. Única API pública do módulo."""

import json
from datetime import UTC, datetime

from sqlalchemy.ext.asyncio import AsyncSession

from orbita.core.crypto import decrypt_optional, encrypt_optional
from orbita.modules.analytics.service import AnalyticsService
from orbita.modules.profile.domain import suggests_disabling_fertility
from orbita.modules.profile.models import Profile
from orbita.modules.profile.repository import ProfileRepository
from orbita.modules.profile.schemas import (
    LifeStageChangeOut,
    LifeStageHistoryItem,
    LifeStageHistoryOut,
    ProfileIn,
    ProfileOut,
)


class ProfileService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repo = ProfileRepository(db)
        self.analytics = AnalyticsService(db)

    async def get(self, user_id: str) -> ProfileOut:
        profile = await self.repo.get_or_create(user_id)
        return self._to_out(profile)

    async def is_onboarding_complete(self, user_id: str) -> bool:
        profile = await self.repo.get(user_id)
        return profile is not None and profile.life_stage is not None

    async def get_life_stage(self, user_id: str) -> str | None:
        profile = await self.repo.get(user_id)
        return profile.life_stage if profile else None

    async def get_fertility_enabled(self, user_id: str) -> bool:
        profile = await self.repo.get(user_id)
        return bool(profile and profile.fertility_enabled)

    async def get_predictions_enabled(self, user_id: str) -> bool:
        profile = await self.repo.get(user_id)
        return bool(profile and profile.predictions_enabled)

    async def get_contraception(self, user_id: str) -> str:
        profile = await self.repo.get(user_id)
        return profile.contraception if profile else "none"

    async def update(self, user_id: str, payload: ProfileIn) -> ProfileOut:
        profile = await self.repo.get_or_create(user_id)
        first_stage = profile.life_stage is None
        if payload.life_stage is not None and payload.life_stage != profile.life_stage:
            await self._change_life_stage(profile, payload.life_stage)
            if first_stage:
                await self.analytics.record(user_id, "onboarding_completed")
        if payload.contraception is not None:
            profile.contraception = payload.contraception
        if payload.conditions is not None:
            profile.conditions_encrypted = encrypt_optional(json.dumps(payload.conditions))
        if payload.fertility_enabled is not None:
            if payload.fertility_enabled != profile.fertility_enabled:
                await self.analytics.record(user_id, "fertility_toggled")
            profile.fertility_enabled = payload.fertility_enabled
        if payload.predictions_enabled is not None:
            profile.predictions_enabled = payload.predictions_enabled
        await self.db.flush()
        return self._to_out(profile)

    async def change_life_stage(self, user_id: str, life_stage: str) -> LifeStageChangeOut:
        profile = await self.repo.get_or_create(user_id)
        if life_stage != profile.life_stage:
            await self._change_life_stage(profile, life_stage)
            await self.db.flush()
        return LifeStageChangeOut(
            life_stage=life_stage,  # type: ignore[arg-type]
            suggest_disable_fertility=(
                profile.fertility_enabled and suggests_disabling_fertility(life_stage)
            ),
            fertility_enabled=profile.fertility_enabled,
        )

    async def life_stage_history(self, user_id: str) -> LifeStageHistoryOut:
        profile = await self.repo.get(user_id)
        rows = await self.repo.list_life_stage_history(user_id)
        return LifeStageHistoryOut(
            current=profile.life_stage if profile else None,  # type: ignore[arg-type]
            history=[
                LifeStageHistoryItem(
                    life_stage=r.life_stage,  # type: ignore[arg-type]
                    started_at=r.started_at,
                    ended_at=r.ended_at,
                )
                for r in rows
            ],
        )

    async def _change_life_stage(self, profile: Profile, life_stage: str) -> None:
        today = datetime.now(UTC).date()
        await self.repo.close_open_life_stage(profile.user_id, today)
        await self.repo.open_life_stage(profile.user_id, life_stage, today)
        profile.life_stage = life_stage
        await self.analytics.record(profile.user_id, "life_stage_changed")

    @staticmethod
    def _to_out(profile: Profile) -> ProfileOut:
        raw = decrypt_optional(profile.conditions_encrypted)
        conditions: list[str] = json.loads(raw) if raw else []
        return ProfileOut(
            life_stage=profile.life_stage,  # type: ignore[arg-type]
            contraception=profile.contraception,  # type: ignore[arg-type]
            conditions=conditions,
            fertility_enabled=profile.fertility_enabled,
            pregnancy_enabled=profile.pregnancy_enabled,
            predictions_enabled=profile.predictions_enabled,
            onboarding_complete=profile.life_stage is not None,
        )
