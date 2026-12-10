"""Export completo e exclusão definitiva da conta."""

import pytest
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine


async def _log_a_day(client: AsyncClient) -> None:
    await client.put(
        "/me/daily-logs/2026-09-02",
        json={
            "bleeding": "medium",
            "pain_level": 6,
            "pain_locations": ["pelve"],
            "symptoms": [{"slug": "colica", "intensity": 2}],
            "medications": [],
            "notes": "anotação pessoal",
        },
    )


async def test_export_brings_everything(client: AsyncClient, user_a: dict[str, object]) -> None:
    await client.put("/me/consents", json={"personal_use": True, "research": False})
    await client.patch("/me/profile", json={"life_stage": "cycling"})
    await _log_a_day(client)

    data = (await client.get("/me/export")).json()

    assert data["account"]["email"] == "a@exemplo.com"
    assert data["profile"]["life_stage"] == "cycling"
    assert len(data["daily_logs"]) == 1
    assert data["daily_logs"][0]["notes"] == "anotação pessoal"
    assert len(data["periods"]) == 1
    assert data["consents"] != []
    assert data["life_stage_history"] != []


async def test_export_requires_session(client: AsyncClient) -> None:
    assert (await client.get("/me/export")).status_code == 401


async def test_delete_needs_confirmation(client: AsyncClient, user_a: dict[str, object]) -> None:
    response = await client.request("DELETE", "/me")
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "confirmacao_ausente"
    assert (await client.get("/me")).status_code == 200


@pytest.mark.parametrize(
    "table", ["profiles", "daily_logs", "periods", "consents", "life_stage_history", "sessions"]
)
async def test_delete_removes_every_table(
    client: AsyncClient, user_a: dict[str, object], engine: AsyncEngine, table: str
) -> None:
    await client.patch("/me/profile", json={"life_stage": "cycling"})
    await _log_a_day(client)

    assert (await client.request("DELETE", "/me?confirm=true")).status_code == 204

    async with engine.begin() as conn:
        rows = await conn.execute(text(f"SELECT count(*) FROM {table}"))  # noqa: S608
        assert rows.scalar_one() == 0
    assert (await client.get("/me")).status_code == 401


async def test_delete_keeps_audit_trail(
    client: AsyncClient, user_a: dict[str, object], engine: AsyncEngine
) -> None:
    await client.request("DELETE", "/me?confirm=true")

    async with engine.begin() as conn:
        actions = (await conn.execute(text("SELECT action FROM audit_log"))).scalars().all()
    assert "account_deleted" in actions
