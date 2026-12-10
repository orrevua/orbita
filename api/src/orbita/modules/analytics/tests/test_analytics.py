"""Eventos de produto: lista fechada e sem nenhum dado de saúde."""

from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from orbita.modules.analytics.domain import EVENT_NAMES, is_allowed


def test_only_known_names_are_allowed() -> None:
    assert is_allowed("daily_log_saved")
    assert not is_allowed("pain_level_8")


def test_no_event_name_mentions_health() -> None:
    forbidden = ("pain", "dor", "symptom", "sintoma", "bleed", "sangra", "note", "nota")
    assert not [name for name in EVENT_NAMES if any(word in name for word in forbidden)]


async def test_signup_and_onboarding_are_recorded(
    client: AsyncClient, user_a: dict[str, object], engine: AsyncEngine
) -> None:
    await client.patch("/me/profile", json={"life_stage": "cycling"})

    async with engine.begin() as conn:
        rows = await conn.execute(text("SELECT name FROM product_events"))
        names = set(rows.scalars().all())
    assert {"account_created", "onboarding_completed", "life_stage_changed"} <= names


async def test_events_store_only_the_name(
    client: AsyncClient, user_a: dict[str, object], engine: AsyncEngine
) -> None:
    await client.put(
        "/me/daily-logs/2026-09-02",
        json={
            "bleeding": "medium",
            "pain_level": 9,
            "pain_locations": [],
            "symptoms": [],
            "medications": [],
            "notes": "texto sensível",
        },
    )

    async with engine.begin() as conn:
        columns = await conn.execute(
            text(
                "SELECT column_name FROM information_schema.columns"
                " WHERE table_name = 'product_events'"
            )
        )
    assert set(columns.scalars().all()) == {
        "id",
        "user_id",
        "name",
        "created_at",
        "updated_at",
        "deleted_at",
    }
