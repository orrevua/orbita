"""HTTP do módulo insights."""

from datetime import UTC, date, datetime, timedelta

from fastapi import APIRouter, Query

from orbita.core.deps import CurrentUserDep, Db
from orbita.modules.insights.schemas import InsightsOut
from orbita.modules.insights.service import InsightsService

router = APIRouter(tags=["insights"])

DEFAULT_WINDOW_DAYS = 90


@router.get("/me/insights", response_model=InsightsOut, operation_id="getInsights")
async def get_insights(
    db: Db,
    user: CurrentUserDep,
    start: date | None = Query(default=None),
    end: date | None = Query(default=None),
) -> InsightsOut:
    final_end = end or datetime.now(UTC).date()
    final_start = start or final_end - timedelta(days=DEFAULT_WINDOW_DAYS)
    return await InsightsService(db).get(user.id, final_start, final_end)
