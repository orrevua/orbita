"""Tela "Hoje" e calendário por etapa, pela API."""

from httpx import AsyncClient


async def _setup(client: AsyncClient, **profile: object) -> None:
    await client.patch("/me/profile", json=profile)


async def _two_cycles(client: AsyncClient) -> None:
    await client.post("/me/periods", json={"start_date": "2026-09-01", "end_date": "2026-09-05"})
    await client.post("/me/periods", json={"start_date": "2026-09-29", "end_date": "2026-10-03"})


async def test_today_without_fertility_omits_ovulation_fields(
    client: AsyncClient, user_a: dict[str, object]
) -> None:
    await _setup(client, life_stage="cycling")
    await _two_cycles(client)

    response = await client.get("/me/today", params={"day": "2026-10-10"})
    assert response.status_code == 200
    # Não basta esconder no front: os campos não podem sequer existir na resposta.
    assert "ovulation_date" not in response.text
    assert "fertile_window_start" not in response.text
    body = response.json()
    assert body["prediction"]["next_period_start"] == "2026-10-27"
    assert body["phase"] == {"phase": "follicular", "cycle_day": 12}
    assert body["show_medical_disclaimer"] is True


async def test_today_with_fertility_includes_ovulation(
    client: AsyncClient, user_a: dict[str, object]
) -> None:
    await _setup(client, life_stage="cycling", fertility_enabled=True)
    await _two_cycles(client)

    body = (await client.get("/me/today", params={"day": "2026-10-10"})).json()
    assert body["prediction"]["ovulation_date"] == "2026-10-13"
    assert body["prediction"]["fertile_window_start"] == "2026-10-08"


async def test_hormonal_iud_has_no_prediction_or_phases(
    client: AsyncClient, user_a: dict[str, object]
) -> None:
    await _setup(client, life_stage="hormonal_contraception", contraception="iud_hormonal")
    await _two_cycles(client)

    body = (await client.get("/me/today", params={"day": "2026-10-10"})).json()
    assert body["prediction"] is None
    assert body["phase"] is None
    assert body["focus"] == "registro"
    assert body["show_medical_disclaimer"] is False


async def test_pill_keeps_prediction_of_withdrawal_bleed(
    client: AsyncClient, user_a: dict[str, object]
) -> None:
    await _setup(client, life_stage="hormonal_contraception", contraception="pill")
    await _two_cycles(client)

    body = (await client.get("/me/today", params={"day": "2026-10-10"})).json()
    assert body["prediction"]["next_period_start"] == "2026-10-27"


async def test_first_cycles_always_low_confidence_with_notice(
    client: AsyncClient, user_a: dict[str, object]
) -> None:
    await _setup(client, life_stage="first_cycles")
    await _two_cycles(client)

    body = (await client.get("/me/today", params={"day": "2026-10-10"})).json()
    assert body["prediction"]["confidence"] == "low"
    assert "primeiros_ciclos_irregularidade_esperada" in body["notices"]


async def test_menopause_bleeding_gets_a_gentle_notice(
    client: AsyncClient, user_a: dict[str, object]
) -> None:
    await _setup(client, life_stage="menopause")
    await client.post("/me/periods", json={"start_date": "2025-01-10", "end_date": "2025-01-14"})
    await client.put("/me/daily-logs/2026-10-10", json={"bleeding": "spotting"})

    body = (await client.get("/me/today", params={"day": "2026-10-10"})).json()
    assert body["prediction"] is None
    assert body["phase"] is None
    assert "menopausa_sangramento" in body["notices"]
    assert body["months_since_last_period"] == 21


async def test_calendar_marks_period_and_prediction(
    client: AsyncClient, user_a: dict[str, object]
) -> None:
    await _setup(client, life_stage="cycling")
    await _two_cycles(client)

    body = (await client.get("/me/calendar", params={"month": "2026-10"})).json()
    days = {day["date"]: day for day in body["days"]}
    assert len(body["days"]) == 31
    assert days["2026-10-01"]["in_period"] is True
    assert days["2026-10-27"]["predicted_period"] is True
    assert body["shows_phases"] is True
    assert body["shows_fertility"] is False
    assert all(day["fertile"] is None for day in body["days"])


async def test_calendar_with_fertility_marks_window(
    client: AsyncClient, user_a: dict[str, object]
) -> None:
    await _setup(client, life_stage="cycling", fertility_enabled=True)
    await _two_cycles(client)

    body = (await client.get("/me/calendar", params={"month": "2026-10"})).json()
    days = {day["date"]: day for day in body["days"]}
    assert body["shows_fertility"] is True
    assert days["2026-10-13"]["fertile"] is True
    assert days["2026-10-20"]["fertile"] is False


async def test_calendar_rejects_bad_month(client: AsyncClient, user_a: dict[str, object]) -> None:
    response = await client.get("/me/calendar", params={"month": "outubro"})
    assert response.status_code == 422


async def test_today_is_isolated_per_user(
    client: AsyncClient, user_a: dict[str, object], other_client: AsyncClient
) -> None:
    await _setup(client, life_stage="cycling")
    await _two_cycles(client)
    await other_client.patch("/me/profile", json={"life_stage": "cycling"})

    body = (await other_client.get("/me/today", params={"day": "2026-10-10"})).json()
    assert body["prediction"] is None
    assert body["cycle_day"] is None
