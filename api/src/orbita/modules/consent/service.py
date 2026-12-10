"""Consentimento: registrar, revogar e consultar o estado atual."""

from sqlalchemy.ext.asyncio import AsyncSession

from orbita.core.config import settings
from orbita.core.db import new_uuid_str
from orbita.modules.consent.models import Consent
from orbita.modules.consent.repository import ConsentRepository
from orbita.modules.consent.schemas import ConsentOut, ConsentStateOut

PURPOSES = ("personal_use", "research")


class ConsentService:
    def __init__(self, db: AsyncSession) -> None:
        self.repo = ConsentRepository(db)

    async def record(self, user_id: str, purpose: str, granted: bool) -> None:
        await self.repo.add(
            Consent(
                id=new_uuid_str(),
                user_id=user_id,
                purpose=purpose,
                granted=granted,
                terms_version=settings.terms_version,
            )
        )

    async def record_many(self, user_id: str, *, personal_use: bool, research: bool) -> None:
        await self.record(user_id, "personal_use", personal_use)
        await self.record(user_id, "research", research)

    async def current_state(self, user_id: str) -> dict[str, bool]:
        """Vale a última linha de cada finalidade."""
        state = dict.fromkeys(PURPOSES, False)
        for consent in await self.repo.list_for_user(user_id):
            if consent.purpose in state:
                state[consent.purpose] = consent.granted
        return state

    async def has_current_personal_use(self, user_id: str) -> bool:
        return (await self.current_state(user_id))["personal_use"]

    async def has_current_research(self, user_id: str) -> bool:
        return (await self.current_state(user_id))["research"]

    async def state_out(self, user_id: str) -> ConsentStateOut:
        history = [
            ConsentOut(
                purpose=c.purpose,  # type: ignore[arg-type]
                granted=c.granted,
                terms_version=c.terms_version,
                created_at=c.created_at,
            )
            for c in await self.repo.list_for_user(user_id)
        ]
        state = await self.current_state(user_id)
        return ConsentStateOut(
            personal_use=state["personal_use"],
            research=state["research"],
            terms_version=settings.terms_version,
            history=history,
        )
