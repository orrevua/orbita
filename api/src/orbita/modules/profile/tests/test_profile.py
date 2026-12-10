"""Perfil: etapa da vida, histórico, módulos e isolamento entre usuárias."""

from httpx import AsyncClient


async def test_profile_starts_without_life_stage(
    client: AsyncClient, user_a: dict[str, object]
) -> None:
    body = (await client.get("/me/profile")).json()
    assert body["life_stage"] is None
    assert body["contraception"] == "none"
    assert body["fertility_enabled"] is False
    assert body["onboarding_complete"] is False


async def test_setting_life_stage_completes_onboarding(
    client: AsyncClient, user_a: dict[str, object]
) -> None:
    body = (await client.patch("/me/profile", json={"life_stage": "cycling"})).json()
    assert body["life_stage"] == "cycling"
    assert body["onboarding_complete"] is True
    assert (await client.get("/me")).json()["onboarding_complete"] is True


async def test_changing_life_stage_closes_previous_history_entry(
    client: AsyncClient, user_a: dict[str, object]
) -> None:
    await client.patch("/me/profile", json={"life_stage": "cycling"})
    await client.put("/me/life-stage", json={"life_stage": "perimenopause"})
    body = (await client.get("/me/life-stage/history")).json()
    assert body["current"] == "perimenopause"
    assert [h["life_stage"] for h in body["history"]] == ["cycling", "perimenopause"]
    assert body["history"][0]["ended_at"] is not None
    assert body["history"][1]["ended_at"] is None


async def test_menopause_suggests_disabling_fertility(
    client: AsyncClient, user_a: dict[str, object]
) -> None:
    await client.patch("/me/profile", json={"life_stage": "cycling", "fertility_enabled": True})
    body = (await client.put("/me/life-stage", json={"life_stage": "menopause"})).json()
    assert body["suggest_disable_fertility"] is True
    # sugerir não é decidir: o módulo continua como a pessoa deixou
    assert body["fertility_enabled"] is True


async def test_conditions_are_stored_encrypted(
    client: AsyncClient, user_a: dict[str, object], engine: object
) -> None:
    from sqlalchemy import text
    from sqlalchemy.ext.asyncio import AsyncEngine

    await client.patch("/me/profile", json={"conditions": ["endometriose"]})
    assert (await client.get("/me/profile")).json()["conditions"] == ["endometriose"]

    assert isinstance(engine, AsyncEngine)
    async with engine.connect() as conn:
        stored = (
            await conn.execute(text("SELECT conditions_encrypted FROM profiles"))
        ).scalar_one()
    assert stored is not None
    assert "endometriose" not in stored


async def test_profile_is_isolated_per_user(
    client: AsyncClient, user_a: dict[str, object], other_client: AsyncClient
) -> None:
    await client.patch("/me/profile", json={"life_stage": "perimenopause"})
    assert (await other_client.get("/me/profile")).json()["life_stage"] is None
    assert (await other_client.get("/me/life-stage/history")).json()["history"] == []


async def test_invalid_life_stage_is_rejected(
    client: AsyncClient, user_a: dict[str, object]
) -> None:
    assert (await client.patch("/me/profile", json={"life_stage": "gravidez"})).status_code == 422
