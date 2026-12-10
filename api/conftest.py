"""Infra de teste: Postgres real, app via ASGI e usuárias prontas."""

import os
from collections.abc import AsyncGenerator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

os.environ.setdefault("ORBITA_ENV", "test")

from orbita.core.config import settings
from orbita.core.db import Base, reset_engine
from orbita.models import Base as ModelsBase  # noqa: F401  (registra as tabelas)

CSRF_HEADERS = {"X-Requested-With": "XMLHttpRequest"}


@pytest.fixture(scope="session")
async def engine() -> AsyncGenerator[AsyncEngine, None]:
    eng = create_async_engine(settings.test_database_url, future=True)
    async with eng.begin() as conn:
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS citext"))
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    reset_engine(eng)
    await _seed_catalogs(eng)
    yield eng
    await eng.dispose()
    reset_engine(None)


async def _seed_catalogs(engine: AsyncEngine) -> None:
    """Os catálogos são seed, não dado de usuária: ficam fora do TRUNCATE."""
    from sqlalchemy.ext.asyncio import async_sessionmaker

    from orbita.seed import seed_pain_locations, seed_symptoms

    async with async_sessionmaker(engine, expire_on_commit=False)() as db:
        await seed_symptoms(db)
        await seed_pain_locations(db)
        await db.commit()


@pytest.fixture(autouse=True)
async def clean_tables(engine: AsyncEngine) -> AsyncGenerator[None, None]:
    yield
    catalogs = {"symptoms", "pain_locations"}
    tables = ", ".join(
        f'"{t.name}"' for t in reversed(Base.metadata.sorted_tables) if t.name not in catalogs
    )
    async with engine.begin() as conn:
        await conn.execute(text(f"TRUNCATE {tables} RESTART IDENTITY CASCADE"))


@pytest.fixture
async def client(engine: AsyncEngine) -> AsyncGenerator[AsyncClient, None]:
    from orbita.main import create_app

    app = create_app()
    transport = ASGITransport(app=app)
    async with AsyncClient(
        transport=transport, base_url="http://test/api/v1", headers=CSRF_HEADERS
    ) as ac:
        yield ac


async def sign_up(
    client: AsyncClient, email: str = "pessoa@exemplo.com", password: str = "senha-forte-123"
) -> dict[str, object]:
    response = await client.post(
        "/auth/sign-up",
        json={"email": email, "password": password, "display_name": "Alex"},
    )
    assert response.status_code == 201, response.text
    return dict(response.json())


@pytest.fixture
async def user_a(client: AsyncClient) -> AsyncGenerator[dict[str, object], None]:
    yield await sign_up(client, "a@exemplo.com")


@pytest.fixture
async def other_client(engine: AsyncEngine) -> AsyncGenerator[AsyncClient, None]:
    """Cliente de uma segunda usuária, para os testes de acesso cruzado."""
    from orbita.main import create_app

    app = create_app()
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test/api/v1", headers=CSRF_HEADERS
    ) as ac:
        await sign_up(ac, "b@exemplo.com")
        yield ac


@pytest.fixture(autouse=True)
def reset_rate_limit() -> None:
    from orbita.core import rate_limit

    rate_limit.reset()
