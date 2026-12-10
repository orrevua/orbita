"""Dependências de request: sessão da usuária, CSRF e papel de admin."""

from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from orbita.core.config import settings
from orbita.core.db import get_db
from orbita.core.errors import NotAuthenticated, PermissionDenied
from orbita.modules.auth.service import AuthService, CurrentUser

Db = Annotated[AsyncSession, Depends(get_db)]

_SAFE_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})


async def require_csrf(request: Request) -> None:
    """Mutação precisa do header `X-Requested-With` (o cookie é SameSite=Lax)."""
    if request.method in _SAFE_METHODS:
        return
    if request.headers.get("x-requested-with") != "XMLHttpRequest":
        raise PermissionDenied("Requisição bloqueada por segurança.", code="csrf_ausente")


async def get_current_user(
    request: Request, db: Db, _: Annotated[None, Depends(require_csrf)]
) -> CurrentUser:
    token = request.cookies.get(settings.session_cookie_name)
    if not token:
        raise NotAuthenticated()
    user = await AuthService(db).authenticate_session(token)
    if user is None:
        raise NotAuthenticated()
    # O log de acesso identifica a requisição só por aqui: nunca pelo corpo.
    request.state.user_id = user.id
    return user


async def get_admin_user(
    user: Annotated[CurrentUser, Depends(get_current_user)],
) -> CurrentUser:
    if user.role != "admin":
        raise PermissionDenied()
    return user


CurrentUserDep = Annotated[CurrentUser, Depends(get_current_user)]
AdminUserDep = Annotated[CurrentUser, Depends(get_admin_user)]
