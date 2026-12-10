"""Consentimento: append-only, revogação e isolamento entre usuárias."""

from httpx import AsyncClient


async def test_consents_start_empty(client: AsyncClient, user_a: dict[str, object]) -> None:
    body = (await client.get("/me/consents")).json()
    assert body["personal_use"] is False
    assert body["research"] is False
    assert body["history"] == []


async def test_grant_and_revoke_keeps_history(
    client: AsyncClient, user_a: dict[str, object]
) -> None:
    await client.put("/me/consents", json={"personal_use": True, "research": True})
    body = (
        await client.post("/me/consents", json={"purpose": "research", "granted": False})
    ).json()
    assert body["personal_use"] is True
    assert body["research"] is False
    # append-only: nada é apagado
    assert len(body["history"]) == 3
    assert [c["granted"] for c in body["history"] if c["purpose"] == "research"] == [True, False]


async def test_consent_records_terms_version(
    client: AsyncClient, user_a: dict[str, object]
) -> None:
    body = (await client.put("/me/consents", json={"personal_use": True, "research": False})).json()
    assert all(c["terms_version"] == body["terms_version"] for c in body["history"])


async def test_me_flags_consent_required_until_granted(
    client: AsyncClient, user_a: dict[str, object]
) -> None:
    assert (await client.get("/me")).json()["consent_required"] is True
    await client.put("/me/consents", json={"personal_use": True, "research": False})
    assert (await client.get("/me")).json()["consent_required"] is False


async def test_consents_are_isolated_per_user(
    client: AsyncClient, user_a: dict[str, object], other_client: AsyncClient
) -> None:
    await client.put("/me/consents", json={"personal_use": True, "research": True})
    body = (await other_client.get("/me/consents")).json()
    assert body["personal_use"] is False
    assert body["history"] == []


async def test_consents_require_session(client: AsyncClient) -> None:
    assert (await client.get("/me/consents")).status_code == 401
