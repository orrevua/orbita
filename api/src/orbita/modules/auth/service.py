"""Casos de uso de conta e sessão. Única API pública do módulo auth."""

from dataclasses import dataclass
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from orbita.core import rate_limit
from orbita.core.crypto import hash_token, new_token
from orbita.core.db import new_uuid_str
from orbita.core.errors import Conflict, NotAuthenticated
from orbita.core.security import hash_password, needs_rehash, verify_password
from orbita.modules.analytics.service import AnalyticsService
from orbita.modules.auth.models import User
from orbita.modules.auth.repository import AuthRepository

LOGIN_LIMIT = 10
LOGIN_WINDOW_SECONDS = 300
SIGNUP_LIMIT = 5
SIGNUP_WINDOW_SECONDS = 3600


@dataclass(frozen=True, slots=True)
class CurrentUser:
    """DTO da sessão. Outros módulos recebem isto, nunca o modelo ORM."""

    id: str
    email: str
    display_name: str
    role: str
    birth_year: int | None
    timezone: str
    created_at: datetime


def _to_current_user(user: User) -> CurrentUser:
    return CurrentUser(
        id=user.id,
        email=user.email,
        display_name=user.display_name,
        role=user.role,
        birth_year=user.birth_year,
        timezone=user.timezone,
        created_at=user.created_at,
    )


class AuthService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repo = AuthRepository(db)
        self.analytics = AnalyticsService(db)

    async def sign_up(
        self,
        *,
        email: str,
        password: str,
        display_name: str,
        birth_year: int | None,
        client_key: str,
        user_agent: str | None,
    ) -> tuple[CurrentUser, str]:
        rate_limit.check(
            f"signup:{client_key}", limit=SIGNUP_LIMIT, window_seconds=SIGNUP_WINDOW_SECONDS
        )
        if await self.repo.get_user_by_email(email):
            raise Conflict("Já existe uma conta com esse e-mail.", code="email_em_uso")
        user = await self.repo.create_user(
            User(
                id=new_uuid_str(),
                email=email,
                password_hash=hash_password(password),
                display_name=display_name,
                birth_year=birth_year,
            )
        )
        await self.analytics.record(user.id, "account_created")
        token = await self._open_session(user.id, user_agent)
        return _to_current_user(user), token

    async def log_in(
        self, *, email: str, password: str, client_key: str, user_agent: str | None
    ) -> tuple[CurrentUser, str]:
        rate_limit.check(
            f"login:{client_key}", limit=LOGIN_LIMIT, window_seconds=LOGIN_WINDOW_SECONDS
        )
        user = await self.repo.get_user_by_email(email)
        if user is None or not verify_password(user.password_hash, password):
            raise NotAuthenticated("E-mail ou senha não conferem.", code="credenciais_invalidas")
        if needs_rehash(user.password_hash):
            await self.repo.update_password_hash(user.id, hash_password(password))
        token = await self._open_session(user.id, user_agent)
        return _to_current_user(user), token

    async def log_out(self, token: str) -> None:
        await self.repo.delete_session(hash_token(token))

    async def authenticate_session(self, token: str) -> CurrentUser | None:
        session = await self.repo.get_valid_session(hash_token(token))
        if session is None:
            return None
        user = await self.repo.get_user(session.user_id)
        if user is None:
            return None
        await self.repo.touch_last_active(user.id)
        return _to_current_user(user)

    async def revoke_all_sessions(self, user_id: str) -> None:
        await self.repo.delete_sessions_of_user(user_id)

    async def delete_user(self, user_id: str) -> None:
        """Hard delete em cascata. Usado só pelo módulo privacy."""
        await self.repo.delete_user(user_id)

    async def get_user(self, user_id: str) -> CurrentUser | None:
        user = await self.repo.get_user(user_id)
        return _to_current_user(user) if user else None

    async def _open_session(self, user_id: str, user_agent: str | None) -> str:
        token = new_token()
        await self.repo.create_session(hash_token(token), user_id, user_agent)
        return token
