"""Port do gateway de pagamento. Só checkout hospedado: nunca vemos cartão."""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Protocol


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

    async def create_subscription_checkout(
        self, *, user_id: str, payer_email: str, plan_code: str
    ) -> Checkout: ...

    async def create_one_off_checkout(
        self, *, user_id: str, payer_email: str, report_id: str, amount_cents: int
    ) -> Checkout: ...

    async def cancel_subscription(self, *, provider_ref: str) -> None: ...

    async def parse_webhook(
        self, *, payload: Mapping[str, Any], headers: Mapping[str, str]
    ) -> WebhookEvent | None:
        """Valida a assinatura e normaliza o evento.

        Devolve `None` quando o gateway manda um aviso que não muda acesso
        (o Mercado Pago manda vários), para o webhook responder 200 sem agir.
        """
        ...
