"""HTTP do módulo tracking: registros diários, períodos e catálogos."""

from datetime import date

from fastapi import APIRouter, Query

from orbita.core.deps import CurrentUserDep, Db
from orbita.core.errors import NotFound
from orbita.modules.profile.service import ProfileService
from orbita.modules.tracking.schemas import (
    DailyLogIn,
    DailyLogOut,
    DailyLogSummary,
    PainLocationOut,
    PeriodIn,
    PeriodOut,
    SymptomOut,
)
from orbita.modules.tracking.service import TrackingService

router = APIRouter(tags=["tracking"])


@router.get("/catalog/symptoms", response_model=list[SymptomOut], operation_id="listSymptoms")
async def list_symptoms(db: Db, life_stage: str | None = Query(default=None)) -> list[SymptomOut]:
    return await TrackingService(db).list_symptoms(life_stage)


@router.get(
    "/catalog/pain-locations",
    response_model=list[PainLocationOut],
    operation_id="listPainLocations",
)
async def list_pain_locations(db: Db) -> list[PainLocationOut]:
    return await TrackingService(db).list_pain_locations()


@router.get(
    "/me/symptoms", response_model=list[SymptomOut], operation_id="listSymptomsForMyLifeStage"
)
async def list_symptoms_for_my_life_stage(db: Db, user: CurrentUserDep) -> list[SymptomOut]:
    """Catálogo já filtrado pela etapa de quem está logada."""
    life_stage = await ProfileService(db).get_life_stage(user.id)
    return await TrackingService(db).list_symptoms(life_stage)


@router.get(
    "/me/daily-logs", response_model=list[DailyLogSummary], operation_id="listDailyLogSummaries"
)
async def list_daily_log_summaries(
    db: Db, user: CurrentUserDep, start: date = Query(), end: date = Query()
) -> list[DailyLogSummary]:
    return await TrackingService(db).list_log_summaries(user.id, start, end)


@router.get("/me/daily-logs/{day}", response_model=DailyLogOut, operation_id="getDailyLog")
async def get_daily_log(day: date, db: Db, user: CurrentUserDep) -> DailyLogOut:
    log = await TrackingService(db).get_log(user.id, day)
    if log is None:
        raise NotFound("Ainda não há registro nesse dia.")
    return log


@router.put("/me/daily-logs/{day}", response_model=DailyLogOut, operation_id="saveDailyLog")
async def save_daily_log(
    day: date, payload: DailyLogIn, db: Db, user: CurrentUserDep
) -> DailyLogOut:
    return await TrackingService(db).save_log(user.id, day, payload)


@router.get("/me/periods", response_model=list[PeriodOut], operation_id="listPeriods")
async def list_periods(db: Db, user: CurrentUserDep) -> list[PeriodOut]:
    return await TrackingService(db).list_periods(user.id)


@router.post("/me/periods", response_model=PeriodOut, status_code=201, operation_id="createPeriod")
async def create_period(payload: PeriodIn, db: Db, user: CurrentUserDep) -> PeriodOut:
    return await TrackingService(db).save_period(user.id, payload)


@router.put("/me/periods/{period_id}", response_model=PeriodOut, operation_id="updatePeriod")
async def update_period(
    period_id: str, payload: PeriodIn, db: Db, user: CurrentUserDep
) -> PeriodOut:
    return await TrackingService(db).update_period(user.id, period_id, payload)


@router.delete("/me/periods/{period_id}", status_code=204, operation_id="deletePeriod")
async def delete_period(period_id: str, db: Db, user: CurrentUserDep) -> None:
    await TrackingService(db).delete_period(user.id, period_id)
