"""Insights básicos e avançados atrás de entitlement."""

from httpx import AsyncClient

from orbita.modules.billing.adapters.fake import signature_for

WINDOW = {"start": "2026-09-01", "end": "2026-10-31"}


async def _log(client: AsyncClient, day: str, **fields: object) -> None:
    await client.put(f"/me/daily-logs/{day}", json=fields)


async def _subscribe(client: AsyncClient, user_id: object) -> None:
    await client.post(
        "/billing/webhook",
        json={"kind": "subscription_paid", "provider_ref": "sub_i", "user_id": user_id},
        headers={"X-Signature": signature_for("sub_i")},
    )


async def test_insights_summarize_pain_and_symptoms(
    client: AsyncClient, user_a: dict[str, object]
) -> None:
    await client.patch("/me/profile", json={"life_stage": "cycling"})
    await _log(
        client,
        "2026-09-02",
        pain_level=8,
        pain_locations=["pelve"],
        symptoms=[{"slug": "colica", "intensity": 3}],
        mood="irritada",
    )
    await _log(client, "2026-09-03", pain_level=0, symptoms=[{"slug": "colica", "intensity": 1}])
    await _log(client, "2026-09-04", pain_level=4, pain_locations=["lombar"])

    body = (await client.get("/me/insights", params=WINDOW)).json()
    assert body["days_logged"] == 3
    assert body["days_with_pain"] == 2
    assert body["average_pain"] == 6.0
    assert body["max_pain"] == 8
    assert body["symptoms"][0] == {
        "slug": "colica",
        "label_pt": "Cólica",
        "days": 2,
        "average_intensity": 2.0,
    }
    assert {item["slug"] for item in body["pain_by_location"]} == {"pelve", "lombar"}
    assert body["moods"][0]["label_pt"] == "Irritada"
    assert body["show_medical_disclaimer"] is True


async def test_advanced_insights_need_plus(client: AsyncClient, user_a: dict[str, object]) -> None:
    await client.patch("/me/profile", json={"life_stage": "cycling"})
    body = (await client.get("/me/insights", params=WINDOW)).json()
    assert body["advanced_available"] is False
    assert body["pain_by_phase"] is None
    assert body["symptoms_by_phase"] is None


async def test_advanced_insights_with_plus(client: AsyncClient, user_a: dict[str, object]) -> None:
    await client.patch("/me/profile", json={"life_stage": "cycling"})
    await _subscribe(client, user_a["id"])
    body = (await client.get("/me/insights", params=WINDOW)).json()
    assert body["advanced_available"] is True
    assert body["pain_by_phase"] == []


async def test_insights_are_isolated_per_user(
    client: AsyncClient, user_a: dict[str, object], other_client: AsyncClient
) -> None:
    await _log(client, "2026-09-02", pain_level=9)
    body = (await other_client.get("/me/insights", params=WINDOW)).json()
    assert body["days_logged"] == 0
    assert body["average_pain"] is None


async def test_insights_require_session(client: AsyncClient) -> None:
    assert (await client.get("/me/insights")).status_code == 401
