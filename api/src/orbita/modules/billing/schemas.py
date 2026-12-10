"""Contrato HTTP do módulo billing."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel

PlanName = Literal["free", "plus"]


class PlanOut(BaseModel):
    code: str
    price_cents: int
    active: bool


class EntitlementsOut(BaseModel):
    """Única fonte de verdade de acesso pago. O front nunca decide "na mão"."""

    plan: PlanName
    full_reports: str | list[str]
    advanced_insights: bool


class SubscriptionOut(BaseModel):
    status: str | None
    current_period_end: datetime | None
    plan_code: str | None


class CheckoutOut(BaseModel):
    checkout_url: str


class OneOffCheckoutIn(BaseModel):
    report_id: str


class WebhookIn(BaseModel):
    """Evento do gateway, não do navegador.

    Esta é a única entrada em que `user_id` vem de fora da sessão, e só é aceita
    depois de conferir a assinatura HMAC do provedor.
    """

    kind: str
    provider_ref: str
    user_id: str
    amount_cents: int = 0
    report_id: str | None = None


class WebhookOut(BaseModel):
    processed: bool
