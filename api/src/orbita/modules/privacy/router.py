"""HTTP de privacidade: export completo e exclusão da conta."""

from typing import Annotated

from fastapi import APIRouter, Query, Response

from orbita.core.deps import CurrentUserDep, Db
from orbita.core.security import clear_session_cookie
from orbita.modules.privacy.schemas import ExportOut
from orbita.modules.privacy.service import PrivacyService

router = APIRouter(tags=["privacy"])


@router.get("/me/export", response_model=ExportOut, operation_id="exportMyData")
async def export_my_data(db: Db, user: CurrentUserDep) -> ExportOut:
    return await PrivacyService(db).export(user)


@router.delete("/me", status_code=204, operation_id="deleteMyAccount")
async def delete_my_account(
    db: Db,
    user: CurrentUserDep,
    confirm: Annotated[bool, Query(description="Confirmação explícita da exclusão.")] = False,
) -> Response:
    await PrivacyService(db).delete_account(user, confirm=confirm)
    response = Response(status_code=204)
    clear_session_cookie(response)
    return response
