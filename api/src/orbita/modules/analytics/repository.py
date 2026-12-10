from sqlalchemy.ext.asyncio import AsyncSession

from orbita.core.db import new_uuid_str
from orbita.modules.analytics.models import AuditLog, ProductEvent


class AnalyticsRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def add_event(self, user_id: str, name: str) -> None:
        self.db.add(ProductEvent(id=new_uuid_str(), user_id=user_id, name=name))
        await self.db.flush()

    async def add_audit(self, actor_id: str | None, action: str, target: str | None) -> None:
        self.db.add(AuditLog(id=new_uuid_str(), actor_id=actor_id, action=action, target=target))
        await self.db.flush()
