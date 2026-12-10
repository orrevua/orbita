"""Acesso ao banco do módulo auth. Toda query de dado da usuária filtra por user_id."""

from datetime import UTC, datetime, timedelta

from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from orbita.core.config import settings
from orbita.modules.auth.models import Session, User


class AuthRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_user_by_email(self, email: str) -> User | None:
        result = await self.db.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    async def get_user(self, user_id: str) -> User | None:
        result = await self.db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    async def create_user(self, user: User) -> User:
        self.db.add(user)
        await self.db.flush()
        return user

    async def create_session(
        self, token_hash: str, user_id: str, user_agent: str | None
    ) -> Session:
        session = Session(
            id=token_hash,
            user_id=user_id,
            expires_at=datetime.now(UTC) + timedelta(days=settings.session_ttl_days),
            user_agent=(user_agent or "")[:255] or None,
        )
        self.db.add(session)
        await self.db.flush()
        return session

    async def get_valid_session(self, token_hash: str) -> Session | None:
        result = await self.db.execute(
            select(Session).where(
                Session.id == token_hash,
                Session.expires_at > datetime.now(UTC),
                Session.deleted_at.is_(None),
            )
        )
        return result.scalar_one_or_none()

    async def delete_session(self, token_hash: str) -> None:
        await self.db.execute(delete(Session).where(Session.id == token_hash))

    async def delete_sessions_of_user(self, user_id: str) -> None:
        await self.db.execute(delete(Session).where(Session.user_id == user_id))

    async def delete_user(self, user_id: str) -> None:
        """Hard delete. As demais tabelas caem por ON DELETE CASCADE."""
        await self.db.execute(delete(User).where(User.id == user_id))

    async def touch_last_active(self, user_id: str) -> None:
        await self.db.execute(
            update(User).where(User.id == user_id).values(last_active_at=datetime.now(UTC))
        )

    async def update_password_hash(self, user_id: str, password_hash: str) -> None:
        await self.db.execute(
            update(User).where(User.id == user_id).values(password_hash=password_hash)
        )
