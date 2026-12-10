"""HTTP do módulo auth: cadastro, login, logout e GET /me."""

from fastapi import APIRouter, Depends, Request, Response

from orbita.core.config import settings
from orbita.core.deps import CurrentUserDep, Db, require_csrf
from orbita.core.security import clear_session_cookie, set_session_cookie
from orbita.modules.auth.schemas import LoginIn, MeOut, SessionOut, SignUpIn
from orbita.modules.auth.service import AuthService
from orbita.modules.consent.service import ConsentService
from orbita.modules.profile.service import ProfileService

router = APIRouter(tags=["auth"])


def _client_key(request: Request) -> str:
    return request.client.host if request.client else "desconhecido"


async def _me_out(db: Db, user: CurrentUserDep) -> MeOut:
    return MeOut(
        id=user.id,
        email=user.email,
        display_name=user.display_name,
        role=user.role,
        birth_year=user.birth_year,
        timezone=user.timezone,
        created_at=user.created_at,
        onboarding_complete=await ProfileService(db).is_onboarding_complete(user.id),
        consent_required=not await ConsentService(db).has_current_personal_use(user.id),
    )


@router.post(
    "/auth/sign-up",
    response_model=MeOut,
    operation_id="signUp",
    status_code=201,
    dependencies=[Depends(require_csrf)],
)
async def sign_up(payload: SignUpIn, request: Request, response: Response, db: Db) -> MeOut:
    user, token = await AuthService(db).sign_up(
        email=payload.email,
        password=payload.password,
        display_name=payload.display_name,
        birth_year=payload.birth_year,
        client_key=_client_key(request),
        user_agent=request.headers.get("user-agent"),
    )
    set_session_cookie(response, token)
    return await _me_out(db, user)


@router.post(
    "/auth/log-in", response_model=MeOut, operation_id="logIn", dependencies=[Depends(require_csrf)]
)
async def log_in(payload: LoginIn, request: Request, response: Response, db: Db) -> MeOut:
    user, token = await AuthService(db).log_in(
        email=payload.email,
        password=payload.password,
        client_key=_client_key(request),
        user_agent=request.headers.get("user-agent"),
    )
    set_session_cookie(response, token)
    return await _me_out(db, user)


@router.post(
    "/auth/log-out",
    response_model=SessionOut,
    operation_id="logOut",
    dependencies=[Depends(require_csrf)],
)
async def log_out(request: Request, response: Response, db: Db) -> SessionOut:
    token = request.cookies.get(settings.session_cookie_name)
    if token:
        await AuthService(db).log_out(token)
    clear_session_cookie(response)
    return SessionOut()


@router.get("/me", response_model=MeOut, operation_id="getMe")
async def get_me(db: Db, user: CurrentUserDep) -> MeOut:
    return await _me_out(db, user)
