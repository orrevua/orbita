"""Painel admin: acesso restrito, supressão de grupos pequenos e export de pesquisa."""

from datetime import date

from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from orbita.modules.admin.domain import age_band, percentage, suppress_small


async def _promote(engine: AsyncEngine, email: str) -> None:
    async with engine.begin() as conn:
        await conn.execute(
            text("UPDATE users SET role = 'admin' WHERE email = :email"), {"email": email}
        )


def test_suppress_small_hides_tiny_groups() -> None:
    assert suppress_small({"cycling": 7, "perimenopause": 4}) == {"cycling": 7}


def test_percentage_needs_a_base() -> None:
    assert percentage(1, 2) is None
    assert percentage(3, 10) == 30.0


def test_age_band_replaces_the_year() -> None:
    today = date(2026, 12, 10)
    assert age_band(1990, today) == "35_39"
    assert age_band(None, today) == "nao_informado"
    assert age_band(1950, today) == "60_ou_mais"


async def test_metrics_require_admin(client: AsyncClient, user_a: dict[str, object]) -> None:
    assert (await client.get("/admin/metrics")).status_code == 403


async def test_metrics_are_aggregated(
    client: AsyncClient, user_a: dict[str, object], engine: AsyncEngine
) -> None:
    await client.patch("/me/profile", json={"life_stage": "cycling"})
    await _promote(engine, "a@exemplo.com")

    data = (await client.get("/admin/metrics")).json()

    assert [r["window_days"] for r in data["retention"]] == [30, 90]
    # Uma pessoa só: nenhum recorte chega ao mínimo de 5.
    assert data["by_life_stage"] == {}
    assert data["subscription_conversion_percent"] is None


async def test_admin_access_is_audited(
    client: AsyncClient, user_a: dict[str, object], engine: AsyncEngine
) -> None:
    await _promote(engine, "a@exemplo.com")
    await client.get("/admin/metrics")

    async with engine.begin() as conn:
        actions = (await conn.execute(text("SELECT action FROM audit_log"))).scalars().all()
    assert "admin_metrics_viewed" in actions


async def test_research_export_respects_consent(
    client: AsyncClient,
    user_a: dict[str, object],
    other_client: AsyncClient,
    engine: AsyncEngine,
) -> None:
    await _promote(engine, "a@exemplo.com")
    await other_client.put("/me/consents", json={"personal_use": True, "research": False})

    without = (await client.get("/admin/research-export.csv")).text
    assert len(without.strip().splitlines()) == 1

    await other_client.put("/me/consents", json={"personal_use": True, "research": True})
    body = (await client.get("/admin/research-export.csv")).text

    lines = body.strip().splitlines()
    assert len(lines) == 2
    assert "b@exemplo.com" not in body
    assert "id_pseudonimo" in lines[0]
    assert lines[1].split(",")[0] != ""
