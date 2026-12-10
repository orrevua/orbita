"""Adapter `fake` do gateway: dev e testes.

TODO(open-question): o gateway real (Mercado Pago, Asaas, Stripe ou Pagar.me)
entra como outro adapter, sem mexer no service.
"""

import hashlib
import hmac
from datetime import UTC, datetime, timedelta
from typing import Any

from orbita.core.config import settings
from orbita.core.errors import PermissionDenied, ValidationError
from orbita.modules.billing.ports import Checkout, WebhookEvent

SUBSCRIPTION_PERIOD_DAYS = 30


class FakePaymentGateway:
    name = "fake"

    def create_subscription_checkout(self, *, user_id: str, plan_code: str) -> Checkout:
        ref = f"sub_{plan_code}_{user_id}"
        return Checkout(
            checkout_url=f"{settings.checkout_return_url}?checkout={ref}", provider_ref=ref
        )

    def create_one_off_checkout(
        self, *, user_id: str, report_id: str, amount_cents: int
    ) -> Checkout:
        ref = f"one_{report_id}_{amount_cents}"
        _ = user_id
        return Checkout(
            checkout_url=f"{settings.checkout_return_url}?checkout={ref}", provider_ref=ref
        )

    def cancel_subscription(self, *, provider_ref: str) -> None:
        _ = provider_ref

    def parse_webhook(self, *, payload: dict[str, Any], signature: str | None) -> WebhookEvent:
        expected = hmac.new(
            settings.payment_webhook_secret.encode("utf-8"),
            str(payload.get("provider_ref", "")).encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        if not signature or not hmac.compare_digest(signature, expected):
            raise PermissionDenied("Webhook sem assinatura válida.", code="webhook_invalido")

        kind = str(payload.get("kind", ""))
        if kind not in (
            "subscription_paid",
            "subscription_past_due",
            "subscription_canceled",
            "one_off_paid",
        ):
            raise ValidationError("Evento de webhook desconhecido.")

        period_end = None
        if kind == "subscription_paid":
            period_end = datetime.now(UTC) + timedelta(days=SUBSCRIPTION_PERIOD_DAYS)

        return WebhookEvent(
            kind=kind,
            provider_ref=str(payload["provider_ref"]),
            user_id=str(payload["user_id"]),
            amount_cents=int(payload.get("amount_cents", 0)),
            current_period_end=period_end,
            report_id=payload.get("report_id") and str(payload["report_id"]),
        )


def signature_for(provider_ref: str) -> str:
    """Usado pelos testes e pelo ambiente local para assinar um webhook falso."""
    return hmac.new(
        settings.payment_webhook_secret.encode("utf-8"),
        provider_ref.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
