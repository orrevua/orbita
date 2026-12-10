"""Engine, sessão e Base do SQLAlchemy."""

from collections.abc import AsyncGenerator
from datetime import datetime
from typing import Any

import uuid_utils
from sqlalchemy import DateTime, MetaData, func
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from orbita.core.config import settings

NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING_CONVENTION)


class TimestampMixin:
    """`created_at`/`updated_at`/`deleted_at` em toda tabela de dado da usuária.

    `deleted_at` é soft delete para a sincronização do futuro app local-first.
    O direito de apagar a conta continua sendo hard delete.
    """

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)


def new_uuid() -> uuid_utils.UUID:
    """UUID v7: ordenável por tempo e gerável no cliente (offline-first)."""
    return uuid_utils.uuid7()


def new_uuid_str() -> str:
    return str(uuid_utils.uuid7())


_engine: AsyncEngine | None = None
_sessionmaker: async_sessionmaker[AsyncSession] | None = None


def get_engine() -> AsyncEngine:
    global _engine
    if _engine is None:
        _engine = create_async_engine(settings.database_url, pool_pre_ping=True, future=True)
    return _engine


def get_sessionmaker() -> async_sessionmaker[AsyncSession]:
    global _sessionmaker
    if _sessionmaker is None:
        _sessionmaker = async_sessionmaker(get_engine(), expire_on_commit=False, autoflush=False)
    return _sessionmaker


def reset_engine(engine: AsyncEngine | None = None, **_: Any) -> None:
    """Usado pelos testes para apontar para o banco de teste."""
    global _engine, _sessionmaker
    _engine = engine
    _sessionmaker = (
        async_sessionmaker(engine, expire_on_commit=False, autoflush=False) if engine else None
    )


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with get_sessionmaker()() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
