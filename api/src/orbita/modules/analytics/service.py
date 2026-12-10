"""Eventos de produto e trilha de auditoria. Única API pública do módulo."""

from sqlalchemy.ext.asyncio import AsyncSession

from orbita.modules.analytics.domain import is_allowed
from orbita.modules.analytics.repository import AnalyticsRepository


class AnalyticsService:
    def __init__(self, db: AsyncSession) -> None:
        self.repo = AnalyticsRepository(db)

    async def record(self, user_id: str, name: str) -> None:
        """Ignora nomes fora da lista: um evento novo precisa entrar em `domain.py`."""
        if is_allowed(name):
            await self.repo.add_event(user_id, name)

    async def audit(self, actor_id: str | None, action: str, target: str | None = None) -> None:
        await self.repo.add_audit(actor_id, action, target)
