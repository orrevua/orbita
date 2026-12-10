from fastapi import APIRouter

from orbita.core.deps import CurrentUserDep, Db
from orbita.modules.profile.schemas import (
    LifeStageChangeOut,
    LifeStageHistoryOut,
    LifeStageIn,
    ProfileIn,
    ProfileOut,
)
from orbita.modules.profile.service import ProfileService

router = APIRouter(tags=["profile"])


@router.get("/me/profile", response_model=ProfileOut, operation_id="getProfile")
async def get_profile(db: Db, user: CurrentUserDep) -> ProfileOut:
    return await ProfileService(db).get(user.id)


@router.patch("/me/profile", response_model=ProfileOut, operation_id="updateProfile")
async def update_profile(payload: ProfileIn, db: Db, user: CurrentUserDep) -> ProfileOut:
    return await ProfileService(db).update(user.id, payload)


@router.put("/me/life-stage", response_model=LifeStageChangeOut, operation_id="changeLifeStage")
async def change_life_stage(
    payload: LifeStageIn, db: Db, user: CurrentUserDep
) -> LifeStageChangeOut:
    return await ProfileService(db).change_life_stage(user.id, payload.life_stage)


@router.get(
    "/me/life-stage/history", response_model=LifeStageHistoryOut, operation_id="getLifeStageHistory"
)
async def get_life_stage_history(db: Db, user: CurrentUserDep) -> LifeStageHistoryOut:
    return await ProfileService(db).life_stage_history(user.id)
