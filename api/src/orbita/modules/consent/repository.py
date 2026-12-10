from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from orbita.modules.consent.models import Consent


class ConsentRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def add(self, consent: Consent) -> Consent:
        self.db.add(consent)
        await self.db.flush()
        return consent

    async def list_for_user(self, user_id: str) -> list[Consent]:
        result = await self.db.execute(
            select(Consent).where(Consent.user_id == user_id).order_by(Consent.created_at.asc())
        )
        return list(result.scalars().all())
