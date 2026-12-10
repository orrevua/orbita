"""Adapter do Mercado Pago. Checkout hospedado: nenhum dado de cartão passa por aqui.

Dois produtos diferentes do MP:

- **avulso**: Checkout Pro, via `/checkout/preferences`;
- **assinatura**: Pre-approval, via `/preapproval`.

O MP não manda o evento pronto: manda só um aviso com o id e o tipo. Quem
descobre o que aconteceu é este adapter, consultando a API com o access token.
Por isso nada é liberado pelo corpo do webhook, só pelo que a API responde.
"""

import hashlib
import hmac
from collections.abc import Mapping
from datetime import datetime
from typing import Any

import httpx

from orbita.core.config import settings
from orbita.core.errors import PermissionDenied, ValidationError
from orbita.modules.billing.ports import Checkout, WebhookEvent

API_BASE = "https://api.mercadopago.com"
CURRENCY = "BRL"
TIMEOUT_SECONDS = 15.0

# `external_reference` é o único canal para levar o nosso id até o webhook.
SUBSCRIPTION_PREFIX = "sub"
ONE_OFF_PREFIX = "one"
REFERENCE_SEPARATOR = "|"

# Status do MP → evento normalizado.
PREAPPROVAL_STATUS = {
    "authorized": "subscription_paid",
    "paused": "subscription_past_due",
    "cancelled": "subscription_canceled",
}
APPROVED_PAYMENT_STATUS = "approved"


def _reference(prefix: str, *parts: str) -> str:
    return REFERENCE_SEPARATOR.join((prefix, *parts))


def _parse_reference(reference: str) -> tuple[str, list[str]]:
    head, *rest = reference.split(REFERENCE_SEPARATOR)
    return head, rest


def _to_cents(amount: object) -> int:
    return round(float(str(amount or 0)) * 100)


def _parse_date(value: object) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value))
    except ValueError:  # pragma: no cover - formato inesperado do gateway
        return None


class MercadoPagoGateway:
    name = "mercadopago"

    def __init__(self, client: httpx.AsyncClient | None = None) -> None:
        self._client = client

    def _open(self) -> httpx.AsyncClient:
        if self._client is not None:
            return self._client
        if not settings.mercadopago_access_token:
            raise ValidationError(
                "Pagamento indisponível no momento.", code="gateway_sem_credencial"
            )
        return httpx.AsyncClient(
            base_url=API_BASE,
            timeout=TIMEOUT_SECONDS,
            headers={"Authorization": f"Bearer {settings.mercadopago_access_token}"},
        )

    async def _request(self, method: str, path: str, json: dict[str, Any] | None = None) -> Any:
        client = self._open()
        try:
            response = await client.request(method, path, json=json)
        finally:
            if self._client is None:
                await client.aclose()
        if response.status_code >= 400:
            # Nunca repassar o corpo do gateway: pode trazer dado do pagador.
            raise ValidationError(
                "O pagamento não pôde ser iniciado agora.", code="gateway_recusou"
            )
        return response.json()

    async def create_subscription_checkout(
        self, *, user_id: str, payer_email: str, plan_code: str
    ) -> Checkout:
        body = {
            "reason": "Órbita Plus",
            "external_reference": _reference(SUBSCRIPTION_PREFIX, user_id),
            "payer_email": payer_email,
            "back_url": settings.checkout_return_url,
            "status": "pending",
            "auto_recurring": {
                "frequency": 1,
                "frequency_type": "months",
                "transaction_amount": settings.plus_monthly_price_cents / 100,
                "currency_id": CURRENCY,
            },
        }
        _ = plan_code
        data = await self._request("POST", "/preapproval", body)
        return Checkout(checkout_url=str(data["init_point"]), provider_ref=str(data["id"]))

    async def create_one_off_checkout(
        self, *, user_id: str, payer_email: str, report_id: str, amount_cents: int
    ) -> Checkout:
        body = {
            "items": [
                {
                    "title": "Relatório completo para consulta",
                    "quantity": 1,
                    "unit_price": amount_cents / 100,
                    "currency_id": CURRENCY,
                }
            ],
            "payer": {"email": payer_email},
            "external_reference": _reference(ONE_OFF_PREFIX, user_id, report_id),
            "back_urls": {
                "success": settings.checkout_return_url,
                "pending": settings.checkout_return_url,
                "failure": settings.checkout_return_url,
            },
            "notification_url": f"{settings.public_api_url}/api/v1/billing/webhook",
        }
        data = await self._request("POST", "/checkout/preferences", body)
        return Checkout(checkout_url=str(data["init_point"]), provider_ref=str(data["id"]))

    async def cancel_subscription(self, *, provider_ref: str) -> None:
        await self._request("PUT", f"/preapproval/{provider_ref}", {"status": "cancelled"})

    async def parse_webhook(
        self, *, payload: Mapping[str, Any], headers: Mapping[str, str]
    ) -> WebhookEvent | None:
        resource_id = _resource_id(payload)
        if not resource_id:
            return None
        _verify_signature(headers, resource_id)

        kind = str(payload.get("type") or payload.get("topic") or "")
        if kind == "payment":
            return await self._from_payment(resource_id)
        if kind in ("subscription_preapproval", "preapproval"):
            return await self._from_preapproval(resource_id)
        if kind == "subscription_authorized_payment":
            return await self._from_authorized_payment(resource_id)
        return None  # merchant_order e afins: não mudam acesso

    async def _from_payment(self, payment_id: str) -> WebhookEvent | None:
        data = await self._request("GET", f"/v1/payments/{payment_id}")
        if str(data.get("status")) != APPROVED_PAYMENT_STATUS:
            return None
        prefix, parts = _parse_reference(str(data.get("external_reference") or ""))
        if prefix != ONE_OFF_PREFIX or len(parts) != 2:
            return None  # cobrança de assinatura chega pelo preapproval
        user_id, report_id = parts
        return WebhookEvent(
            kind="one_off_paid",
            provider_ref=f"mp_payment_{payment_id}",
            user_id=user_id,
            amount_cents=_to_cents(data.get("transaction_amount")),
            report_id=report_id,
        )

    async def _from_preapproval(self, preapproval_id: str) -> WebhookEvent | None:
        data = await self._request("GET", f"/preapproval/{preapproval_id}")
        kind = PREAPPROVAL_STATUS.get(str(data.get("status")))
        if kind is None:
            return None  # `pending`: ainda não autorizada
        prefix, parts = _parse_reference(str(data.get("external_reference") or ""))
        if prefix != SUBSCRIPTION_PREFIX or not parts:
            raise ValidationError("Assinatura sem referência do Órbita.")
        return WebhookEvent(
            kind=kind,
            provider_ref=f"mp_preapproval_{preapproval_id}",
            user_id=parts[0],
            amount_cents=_to_cents(data.get("auto_recurring", {}).get("transaction_amount")),
            current_period_end=_parse_date(data.get("next_payment_date")),
        )

    async def _from_authorized_payment(self, authorized_payment_id: str) -> WebhookEvent | None:
        """Cobrança mensal da assinatura: renova o período da mesma assinatura."""
        data = await self._request("GET", f"/authorized_payments/{authorized_payment_id}")
        preapproval_id = str(data.get("preapproval_id") or "")
        if not preapproval_id:
            return None
        event = await self._from_preapproval(preapproval_id)
        return event


def _resource_id(payload: Mapping[str, Any]) -> str:
    data = payload.get("data")
    if isinstance(data, Mapping) and data.get("id"):
        return str(data["id"])
    if payload.get("id"):
        return str(payload["id"])
    return ""


def _verify_signature(headers: Mapping[str, str], resource_id: str) -> None:
    """`x-signature: ts=...,v1=...` sobre `id:<id>;request-id:<req>;ts:<ts>;`."""
    secret = settings.payment_webhook_secret
    raw = headers.get("x-signature", "")
    parts = dict(piece.split("=", 1) for piece in raw.split(",") if "=" in piece)
    timestamp = parts.get("ts", "").strip()
    received = parts.get("v1", "").strip()
    if not secret or not timestamp or not received:
        raise PermissionDenied("Webhook sem assinatura válida.", code="webhook_invalido")

    request_id = headers.get("x-request-id", "")
    manifest = f"id:{resource_id};request-id:{request_id};ts:{timestamp};"
    expected = hmac.new(secret.encode("utf-8"), manifest.encode("utf-8"), hashlib.sha256)
    if not hmac.compare_digest(received, expected.hexdigest()):
        raise PermissionDenied("Webhook sem assinatura válida.", code="webhook_invalido")
