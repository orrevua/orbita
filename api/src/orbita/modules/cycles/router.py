"""HTTP do módulo cycles: tela "Hoje" e calendário."""

from datetime import UTC, date, datetime

from fastapi import APIRouter, Query

from orbita.core.deps import CurrentUserDep, Db
from orbita.modules.cycles.schemas import CalendarOut, TodayOut
from orbita.modules.cycles.service import CyclesService

router = APIRouter(tags=["cycles"])


@router.get("/me/today", response_model=TodayOut, operation_id="getToday")
async def get_today(
    db: Db, user: CurrentUserDep, day: date | None = Query(default=None)
) -> TodayOut:
    return await CyclesService(db).today(user.id, day or datetime.now(UTC).date())


@router.get("/me/calendar", response_model=CalendarOut, operation_id="getCalendar")
async def get_calendar(db: Db, user: CurrentUserDep, month: str = Query()) -> CalendarOut:
    return await CyclesService(db).calendar(user.id, month)
