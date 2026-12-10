from fastapi import APIRouter

from orbita.core.deps import CurrentUserDep, Db
from orbita.modules.consent.schemas import ConsentIn, ConsentsIn, ConsentStateOut
from orbita.modules.consent.service import ConsentService

router = APIRouter(tags=["consent"])


@router.get("/me/consents", response_model=ConsentStateOut, operation_id="getConsents")
async def get_consents(db: Db, user: CurrentUserDep) -> ConsentStateOut:
    return await ConsentService(db).state_out(user.id)


@router.put("/me/consents", response_model=ConsentStateOut, operation_id="setConsents")
async def set_consents(payload: ConsentsIn, db: Db, user: CurrentUserDep) -> ConsentStateOut:
    service = ConsentService(db)
    await service.record_many(user.id, personal_use=payload.personal_use, research=payload.research)
    return await service.state_out(user.id)


@router.post("/me/consents", response_model=ConsentStateOut, operation_id="updateConsent")
async def update_consent(payload: ConsentIn, db: Db, user: CurrentUserDep) -> ConsentStateOut:
    service = ConsentService(db)
    await service.record(user.id, payload.purpose, payload.granted)
    return await service.state_out(user.id)
