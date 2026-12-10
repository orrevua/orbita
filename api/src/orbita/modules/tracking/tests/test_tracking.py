"""Registro diário, períodos e catálogos, com isolamento entre usuárias."""

from httpx import AsyncClient

LOG_PAYLOAD = {
    "bleeding": "medium",
    "pain_level": 7,
    "pain_locations": ["pelve", "lombar"],
    "symptoms": [{"slug": "colica", "intensity": 3}],
    "medications": [{"name": "Ibuprofeno 400mg", "note": "de manhã"}],
    "mood": "irritada",
    "energy": 2,
    "libido": 1,
    "sleep_hours": 6.5,
    "sleep_quality": 2,
    "notes": "Dor forte ao acordar",
}


async def test_catalog_is_seeded(client: AsyncClient) -> None:
    symptoms = (await client.get("/catalog/symptoms")).json()
    assert any(s["slug"] == "colica" for s in symptoms)
    locations = (await client.get("/catalog/pain-locations")).json()
    assert any(p["slug"] == "pelve" for p in locations)


async def test_symptom_catalog_filters_by_life_stage(client: AsyncClient) -> None:
    menopause = (await client.get("/catalog/symptoms", params={"life_stage": "menopause"})).json()
    slugs = {s["slug"] for s in menopause}
    assert "fogachos" in slugs
    assert "colica" not in slugs


async def test_save_and_read_daily_log(client: AsyncClient, user_a: dict[str, object]) -> None:
    saved = await client.put("/me/daily-logs/2026-10-02", json=LOG_PAYLOAD)
    assert saved.status_code == 200
    body = saved.json()
    assert body["pain_level"] == 7
    assert sorted(body["pain_locations"]) == ["lombar", "pelve"]
    assert body["symptoms"] == [{"slug": "colica", "intensity": 3}]
    assert body["medications"][0]["name"] == "Ibuprofeno 400mg"
    assert body["notes"] == "Dor forte ao acordar"

    read = (await client.get("/me/daily-logs/2026-10-02")).json()
    assert read["id"] == body["id"]
    assert read["mood"] == "irritada"


async def test_saving_twice_replaces_children(
    client: AsyncClient, user_a: dict[str, object]
) -> None:
    await client.put("/me/daily-logs/2026-10-02", json=LOG_PAYLOAD)
    body = (
        await client.put(
            "/me/daily-logs/2026-10-02",
            json={**LOG_PAYLOAD, "symptoms": [], "pain_locations": ["cabeca"]},
        )
    ).json()
    assert body["symptoms"] == []
    assert body["pain_locations"] == ["cabeca"]


async def test_notes_are_stored_encrypted(
    client: AsyncClient, user_a: dict[str, object], engine: object
) -> None:
    from sqlalchemy import text
    from sqlalchemy.ext.asyncio import AsyncEngine

    await client.put("/me/daily-logs/2026-10-02", json=LOG_PAYLOAD)
    assert isinstance(engine, AsyncEngine)
    async with engine.connect() as conn:
        stored = (await conn.execute(text("SELECT notes_encrypted FROM daily_logs"))).scalar_one()
    assert stored is not None
    assert "Dor forte" not in stored


async def test_bleeding_opens_and_extends_a_period(
    client: AsyncClient, user_a: dict[str, object]
) -> None:
    await client.put("/me/daily-logs/2026-10-02", json={"bleeding": "medium"})
    await client.put("/me/daily-logs/2026-10-03", json={"bleeding": "light"})
    periods = (await client.get("/me/periods")).json()
    assert len(periods) == 1
    assert periods[0]["start_date"] == "2026-10-02"
    assert periods[0]["end_date"] == "2026-10-03"


async def test_spotting_does_not_open_a_period(
    client: AsyncClient, user_a: dict[str, object]
) -> None:
    await client.put("/me/daily-logs/2026-10-02", json={"bleeding": "spotting"})
    assert (await client.get("/me/periods")).json() == []


async def test_period_crud(client: AsyncClient, user_a: dict[str, object]) -> None:
    created = await client.post(
        "/me/periods", json={"start_date": "2026-09-01", "end_date": "2026-09-05"}
    )
    assert created.status_code == 201
    period_id = created.json()["id"]

    updated = await client.put(
        f"/me/periods/{period_id}", json={"start_date": "2026-09-01", "end_date": "2026-09-06"}
    )
    assert updated.json()["end_date"] == "2026-09-06"

    assert (await client.delete(f"/me/periods/{period_id}")).status_code == 204
    assert (await client.get("/me/periods")).json() == []


async def test_period_with_end_before_start_is_rejected(
    client: AsyncClient, user_a: dict[str, object]
) -> None:
    response = await client.post(
        "/me/periods", json={"start_date": "2026-09-10", "end_date": "2026-09-01"}
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "dados_invalidos"


async def test_daily_logs_are_isolated_per_user(
    client: AsyncClient, user_a: dict[str, object], other_client: AsyncClient
) -> None:
    await client.put("/me/daily-logs/2026-10-02", json=LOG_PAYLOAD)
    assert (await other_client.get("/me/daily-logs/2026-10-02")).status_code == 404
    assert (
        await other_client.get(
            "/me/daily-logs", params={"start": "2026-10-01", "end": "2026-10-31"}
        )
    ).json() == []
    assert (await other_client.get("/me/periods")).json() == []


async def test_other_user_cannot_change_my_period(
    client: AsyncClient, user_a: dict[str, object], other_client: AsyncClient
) -> None:
    period_id = (
        await client.post("/me/periods", json={"start_date": "2026-09-01", "end_date": None})
    ).json()["id"]

    stolen = await other_client.put(
        f"/me/periods/{period_id}", json={"start_date": "2020-01-01", "end_date": None}
    )
    assert stolen.status_code == 404
    assert (await other_client.delete(f"/me/periods/{period_id}")).status_code == 404
    assert (await client.get("/me/periods")).json()[0]["start_date"] == "2026-09-01"


async def test_daily_log_requires_session(client: AsyncClient) -> None:
    assert (await client.get("/me/daily-logs/2026-10-02")).status_code == 401
    assert (await client.put("/me/daily-logs/2026-10-02", json={})).status_code == 401
