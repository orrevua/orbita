"""Adapter do Mercado Pago, com a API do gateway simulada (nenhuma chamada real)."""

import hashlib
import hmac
from typing import Any

import httpx
import pytest

from orbita.core.config import settings
from orbita.core.errors import PermissionDenied, ValidationError
from orbita.modules.billing.adapters.mercadopago import MercadoPagoGateway

PREAPPROVAL_ID = "2c93808490"
PAYMENT_ID = "1234567890"


def _gateway(routes: dict[str, Any]) -> MercadoPagoGateway:
    def handler(request: httpx.Request) -> httpx.Response:
        body = routes.get(request.url.path)
        if body is None:
            return httpx.Response(404, json={"message": "not found"})
        return httpx.Response(200, json=body)

    client = httpx.AsyncClient(transport=httpx.MockTransport(handler), base_url="https://mp.test")
    return MercadoPagoGateway(client=client)


def _signed(resource_id: str, request_id: str = "req-1", ts: str = "1700000000") -> dict[str, str]:
    manifest = f"id:{resource_id};request-id:{request_id};ts:{ts};"
    v1 = hmac.new(
        settings.payment_webhook_secret.encode("utf-8"), manifest.encode("utf-8"), hashlib.sha256
    ).hexdigest()
    return {"x-signature": f"ts={ts},v1={v1}", "x-request-id": request_id}


async def test_subscription_checkout_sends_the_user_in_the_reference() -> None:
    seen: dict[str, Any] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        import json

        seen.update(json.loads(request.content))
        return httpx.Response(200, json={"id": PREAPPROVAL_ID, "init_point": "https://mp/sub"})

    client = httpx.AsyncClient(transport=httpx.MockTransport(handler), base_url="https://mp.test")
    checkout = await MercadoPagoGateway(client=client).create_subscription_checkout(
        user_id="u-1", payer_email="pessoa@exemplo.com", plan_code="plus_monthly"
    )

    assert checkout.checkout_url == "https://mp/sub"
    assert checkout.provider_ref == PREAPPROVAL_ID
    assert seen["external_reference"] == "sub|u-1"
    assert seen["auto_recurring"]["currency_id"] == "BRL"


async def test_one_off_checkout_carries_user_and_report() -> None:
    seen: dict[str, Any] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        import json

        seen.update(json.loads(request.content))
        return httpx.Response(200, json={"id": "pref-1", "init_point": "https://mp/one"})

    client = httpx.AsyncClient(transport=httpx.MockTransport(handler), base_url="https://mp.test")
    checkout = await MercadoPagoGateway(client=client).create_one_off_checkout(
        user_id="u-1", payer_email="pessoa@exemplo.com", report_id="r-1", amount_cents=1900
    )

    assert checkout.checkout_url == "https://mp/one"
    assert seen["external_reference"] == "one|u-1|r-1"
    assert seen["items"][0]["unit_price"] == 19.0


async def test_webhook_without_valid_signature_is_refused() -> None:
    gateway = _gateway({})
    with pytest.raises(PermissionDenied):
        await gateway.parse_webhook(
            payload={"type": "payment", "data": {"id": PAYMENT_ID}},
            headers={"x-signature": "ts=1,v1=errado"},
        )


async def test_approved_payment_becomes_a_one_off_event() -> None:
    gateway = _gateway(
        {
            f"/v1/payments/{PAYMENT_ID}": {
                "status": "approved",
                "transaction_amount": 19.0,
                "external_reference": "one|u-1|r-1",
            }
        }
    )

    event = await gateway.parse_webhook(
        payload={"type": "payment", "data": {"id": PAYMENT_ID}}, headers=_signed(PAYMENT_ID)
    )

    assert event is not None
    assert event.kind == "one_off_paid"
    assert event.user_id == "u-1"
    assert event.report_id == "r-1"
    assert event.amount_cents == 1900
    assert event.provider_ref == f"mp_payment_{PAYMENT_ID}"


async def test_pending_payment_releases_nothing() -> None:
    gateway = _gateway(
        {f"/v1/payments/{PAYMENT_ID}": {"status": "pending", "external_reference": "one|u-1|r-1"}}
    )

    event = await gateway.parse_webhook(
        payload={"type": "payment", "data": {"id": PAYMENT_ID}}, headers=_signed(PAYMENT_ID)
    )

    assert event is None


@pytest.mark.parametrize(
    ("status", "kind"),
    [
        ("authorized", "subscription_paid"),
        ("paused", "subscription_past_due"),
        ("cancelled", "subscription_canceled"),
    ],
)
async def test_preapproval_status_becomes_the_subscription_event(status: str, kind: str) -> None:
    gateway = _gateway(
        {
            f"/preapproval/{PREAPPROVAL_ID}": {
                "status": status,
                "external_reference": "sub|u-1",
                "next_payment_date": "2027-01-10T12:00:00.000-03:00",
                "auto_recurring": {"transaction_amount": 15.0},
            }
        }
    )

    event = await gateway.parse_webhook(
        payload={"type": "subscription_preapproval", "data": {"id": PREAPPROVAL_ID}},
        headers=_signed(PREAPPROVAL_ID),
    )

    assert event is not None
    assert event.kind == kind
    assert event.user_id == "u-1"
    assert event.amount_cents == 1500
    assert event.provider_ref == f"mp_preapproval_{PREAPPROVAL_ID}"
    assert event.current_period_end is not None


async def test_monthly_charge_renews_the_same_subscription() -> None:
    """A renovação precisa cair na mesma assinatura: o ref é o do preapproval."""
    gateway = _gateway(
        {
            "/authorized_payments/999": {"preapproval_id": PREAPPROVAL_ID},
            f"/preapproval/{PREAPPROVAL_ID}": {
                "status": "authorized",
                "external_reference": "sub|u-1",
                "auto_recurring": {"transaction_amount": 15.0},
            },
        }
    )

    event = await gateway.parse_webhook(
        payload={"type": "subscription_authorized_payment", "data": {"id": "999"}},
        headers=_signed("999"),
    )

    assert event is not None
    assert event.provider_ref == f"mp_preapproval_{PREAPPROVAL_ID}"


async def test_unknown_notification_is_ignored() -> None:
    gateway = _gateway({})

    event = await gateway.parse_webhook(
        payload={"type": "merchant_order", "data": {"id": "1"}}, headers=_signed("1")
    )

    assert event is None


async def test_gateway_error_does_not_leak_the_body() -> None:
    gateway = _gateway({})
    with pytest.raises(ValidationError) as error:
        await gateway.create_subscription_checkout(
            user_id="u-1", payer_email="pessoa@exemplo.com", plan_code="plus_monthly"
        )
    assert "not found" not in str(error.value)
