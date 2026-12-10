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


class WebhookOut(BaseModel):
    processed: bool
