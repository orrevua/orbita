"""Entitlements, webhooks idempotentes e queda para free."""

from datetime import UTC, datetime, timedelta

import pytest
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from orbita.core.config import settings
from orbita.modules.billing import dev_router
from orbita.modules.billing.adapters.fake import signature_for


async def _webhook(client: AsyncClient, **payload: object) -> dict[str, object]:
    ref = str(payload["provider_ref"])
    response = await client.post(
        "/billing/webhook", json=payload, headers={"X-Signature": signature_for(ref)}
    )
    assert response.status_code == 200, response.text
    return dict(response.json())


async def test_free_by_default(client: AsyncClient, user_a: dict[str, object]) -> None:
    body = (await client.get("/me/entitlements")).json()
    assert body == {"plan": "free", "full_reports": [], "advanced_insights": False}


async def test_plans_come_from_env(client: AsyncClient) -> None:
    plans = (await client.get("/plans")).json()
    assert any(plan["code"] == "plus_monthly" for plan in plans)


async def test_subscription_paid_webhook_unlocks_plus(
    client: AsyncClient, user_a: dict[str, object]
) -> None:
    await _webhook(
        client,
        kind="subscription_paid",
        provider_ref="sub_1",
        user_id=user_a["id"],
        amount_cents=1500,
    )
    body = (await client.get("/me/entitlements")).json()
    assert body["plan"] == "plus"
    assert body["full_reports"] == "unlimited"
    assert body["advanced_insights"] is True


async def test_duplicate_webhook_is_idempotent(
    client: AsyncClient, user_a: dict[str, object]
) -> None:
    payload = {
        "kind": "one_off_paid",
        "provider_ref": "one_1",
        "user_id": user_a["id"],
        "amount_cents": 1900,
        "report_id": "rel-1",
    }
    assert (await _webhook(client, **payload))["processed"] is True
    assert (await _webhook(client, **payload))["processed"] is False

    body = (await client.get("/me/entitlements")).json()
    assert body["full_reports"] == ["rel-1"]
    assert body["plan"] == "free"


async def test_webhook_without_valid_signature_is_rejected(
    client: AsyncClient, user_a: dict[str, object]
) -> None:
    response = await client.post(
        "/billing/webhook",
        json={"kind": "subscription_paid", "provider_ref": "sub_x", "user_id": user_a["id"]},
        headers={"X-Signature": "assinatura-errada"},
    )
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "webhook_invalido"
    assert (await client.get("/me/entitlements")).json()["plan"] == "free"


async def test_past_due_keeps_access_until_period_end_then_falls_to_free(
    client: AsyncClient, user_a: dict[str, object], engine: AsyncEngine
) -> None:
    await _webhook(client, kind="subscription_paid", provider_ref="sub_2", user_id=user_a["id"])
    await _webhook(client, kind="subscription_past_due", provider_ref="sub_2", user_id=user_a["id"])
    # Ainda dentro do período pago: segue com acesso.
    assert (await client.get("/me/entitlements")).json()["plan"] == "plus"

    past = datetime.now(UTC) - timedelta(days=1)
    async with engine.begin() as conn:
        await conn.execute(
            text("UPDATE subscriptions SET current_period_end = :end WHERE provider_ref = 'sub_2'"),
            {"end": past},
        )
    assert (await client.get("/me/entitlements")).json()["plan"] == "free"


async def test_checkout_returns_hosted_url(client: AsyncClient, user_a: dict[str, object]) -> None:
    body = (await client.post("/me/subscription/checkout")).json()
    assert body["checkout_url"].startswith("http")


async def test_entitlements_are_isolated_per_user(
    client: AsyncClient, user_a: dict[str, object], other_client: AsyncClient
) -> None:
    await _webhook(client, kind="subscription_paid", provider_ref="sub_3", user_id=user_a["id"])
    assert (await other_client.get("/me/entitlements")).json()["plan"] == "free"


async def test_dev_checkout_grants_access(client: AsyncClient, user_a: dict[str, object]) -> None:
    """O atalho de dev libera pelo mesmo webhook da produção, não por um desvio."""
    checkout_url = (await client.post("/me/subscription/checkout")).json()["checkout_url"]
    ref = checkout_url.split("ref=")[1]

    response = await client.get("/dev/billing/pay", params={"ref": ref})

    assert response.status_code == 303
    assert (await client.get("/me/entitlements")).json()["plan"] == "plus"


async def test_dev_checkout_requires_session(client: AsyncClient) -> None:
    assert (await client.get("/dev/billing/pay", params={"ref": "sub_x"})).status_code == 401


async def test_dev_checkout_is_off_outside_dev(monkeypatch: pytest.MonkeyPatch) -> None:
    """Em produção a rota não chega nem a ser registrada."""
    monkeypatch.setattr(settings, "env", "production")
    assert dev_router.is_enabled() is False
