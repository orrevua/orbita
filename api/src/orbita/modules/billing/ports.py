"""Port do gateway de pagamento. Só checkout hospedado: nunca vemos cartão."""

from dataclasses import dataclass
from datetime import datetime
from typing import Protocol


@dataclass(frozen=True, slots=True)
class Checkout:
    """O que o front precisa para mandar a pessoa ao checkout do gateway."""

    checkout_url: str
    provider_ref: str


@dataclass(frozen=True, slots=True)
class WebhookEvent:
    """Evento normalizado do gateway. `provider_ref` é a chave de idempotência."""

    kind: str  # subscription_paid | subscription_past_due | subscription_canceled | one_off_paid
    provider_ref: str
    user_id: str
    amount_cents: int
    current_period_end: datetime | None = None
    report_id: str | None = None


class PaymentGateway(Protocol):
    name: str

    def create_subscription_checkout(self, *, user_id: str, plan_code: str) -> Checkout: ...

    def create_one_off_checkout(
        self, *, user_id: str, report_id: str, amount_cents: int
    ) -> Checkout: ...

    def cancel_subscription(self, *, provider_ref: str) -> None: ...

    def parse_webhook(self, *, payload: dict[str, object], signature: str | None) -> WebhookEvent:
        """Valida a assinatura do webhook e devolve o evento normalizado."""
        ...
