"""Relatório básico grátis, completo pago e isolamento entre usuárias."""

import sys

import pytest
from httpx import AsyncClient

from orbita.modules.billing.adapters.fake import signature_for

PERIOD = {"period_start": "2026-09-01", "period_end": "2026-10-31"}


async def _log_a_painful_day(client: AsyncClient) -> None:
    await client.put(
        "/me/daily-logs/2026-09-02",
        json={
            "bleeding": "medium",
            "pain_level": 8,
            "pain_locations": ["pelve"],
            "symptoms": [{"slug": "colica", "intensity": 3}],
            "medications": [{"name": "Ibuprofeno", "note": None}],
            "notes": "Segredo da consulta",
        },
    )


async def _pay(client: AsyncClient, user_id: object, **payload: object) -> None:
    ref = str(payload["provider_ref"])
    await client.post(
        "/billing/webhook",
        json={"user_id": user_id, "amount_cents": 1900, **payload},
        headers={"X-Signature": signature_for(ref)},
    )


async def test_basic_report_is_free_and_ready(
    client: AsyncClient, user_a: dict[str, object]
) -> None:
    await client.patch("/me/profile", json={"life_stage": "cycling"})
    await _log_a_painful_day(client)

    created = (await client.post("/me/reports", json={"kind": "basic", **PERIOD})).json()
    assert created["access"] == "free"
    assert created["status"] == "ready"

    content = (await client.get(f"/me/reports/{created['id']}")).json()
    assert content["days_logged"] == 1
    assert content["top_symptoms"] == ["Cólica"]
    assert content["medical_disclaimer"].startswith("As previsões são estimativas")
    # Básico não traz dor detalhada nem notas.
    assert content["pain_curve"] is None
    assert content["notes"] is None


async def test_full_report_requires_payment(client: AsyncClient, user_a: dict[str, object]) -> None:
    await _log_a_painful_day(client)
    created = (await client.post("/me/reports", json={"kind": "full", **PERIOD})).json()
    assert created["status"] == "pending_payment"

    blocked = await client.get(f"/me/reports/{created['id']}")
    assert blocked.status_code == 402
    assert blocked.json()["error"]["code"] == "pagamento_necessario"


async def test_one_off_payment_unlocks_only_that_report(
    client: AsyncClient, user_a: dict[str, object]
) -> None:
    await _log_a_painful_day(client)
    first = (await client.post("/me/reports", json={"kind": "full", **PERIOD})).json()
    second = (await client.post("/me/reports", json={"kind": "full", **PERIOD})).json()

    await _pay(
        client,
        user_a["id"],
        kind="one_off_paid",
        provider_ref=f"one_{first['id']}",
        report_id=first["id"],
    )

    unlocked = await client.get(f"/me/reports/{first['id']}")
    assert unlocked.status_code == 200
    assert unlocked.json()["days_with_pain"] == 1
    assert unlocked.json()["pain_by_location"][0]["label_pt"] == "Pelve"

    assert (await client.get(f"/me/reports/{second['id']}")).status_code == 402


async def test_subscription_unlocks_every_full_report(
    client: AsyncClient, user_a: dict[str, object]
) -> None:
    await _log_a_painful_day(client)
    await _pay(client, user_a["id"], kind="subscription_paid", provider_ref="sub_r")
    report = (await client.post("/me/reports", json={"kind": "full", **PERIOD})).json()
    assert report["status"] == "ready"
    assert (await client.get(f"/me/reports/{report['id']}")).status_code == 200


async def test_notes_only_when_asked(client: AsyncClient, user_a: dict[str, object]) -> None:
    await _log_a_painful_day(client)
    await _pay(client, user_a["id"], kind="subscription_paid", provider_ref="sub_n")
    report = (await client.post("/me/reports", json={"kind": "full", **PERIOD})).json()

    without = (await client.get(f"/me/reports/{report['id']}")).json()
    assert without["notes"] is None

    with_notes = (
        await client.get(
            f"/me/reports/{report['id']}",
            params={"include_notes": "true", "questions": "Posso trocar de método?"},
        )
    ).json()
    assert with_notes["notes"][0]["text"] == "Segredo da consulta"
    assert with_notes["questions"] == "Posso trocar de método?"


async def test_pdf_is_generated(client: AsyncClient, user_a: dict[str, object]) -> None:
    await _log_a_painful_day(client)
    report = (await client.post("/me/reports", json={"kind": "basic", **PERIOD})).json()

    response = await client.get(f"/me/reports/{report['id']}/pdf")
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert response.content.startswith(b"%PDF")


async def test_reports_are_isolated_per_user(
    client: AsyncClient, user_a: dict[str, object], other_client: AsyncClient
) -> None:
    report = (await client.post("/me/reports", json={"kind": "basic", **PERIOD})).json()
    assert (await other_client.get(f"/me/reports/{report['id']}")).status_code == 404
    assert (await other_client.get("/me/reports")).json() == []


async def test_period_backwards_is_rejected(client: AsyncClient, user_a: dict[str, object]) -> None:
    response = await client.post(
        "/me/reports",
        json={"kind": "basic", "period_start": "2026-10-01", "period_end": "2026-09-01"},
    )
    assert response.status_code == 422


async def test_pdf_without_weasyprint_says_so(
    client: AsyncClient, user_a: dict[str, object], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Sem as libs de render (comum no Windows) a resposta é clara, não um 500."""
    monkeypatch.setitem(sys.modules, "weasyprint", None)
    report = (await client.post("/me/reports", json={"kind": "basic", **PERIOD})).json()

    response = await client.get(f"/me/reports/{report['id']}/pdf")

    assert response.status_code == 503
    assert response.json()["error"]["code"] == "pdf_indisponivel"
