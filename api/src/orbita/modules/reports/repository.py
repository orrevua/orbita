from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from orbita.modules.reports.models import Report


class ReportRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def add(self, report: Report) -> Report:
        self.db.add(report)
        await self.db.flush()
        return report

    async def get(self, user_id: str, report_id: str) -> Report | None:
        result = await self.db.execute(
            select(Report).where(Report.user_id == user_id, Report.id == report_id)
        )
        return result.scalar_one_or_none()

    async def list_for_user(self, user_id: str) -> list[Report]:
        result = await self.db.execute(
            select(Report).where(Report.user_id == user_id).order_by(Report.created_at.desc())
        )
        return list(result.scalars().all())
