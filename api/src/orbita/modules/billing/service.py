"""Casos de uso de cobrança. `get_entitlements` é a única fonte de acesso pago."""

from collections.abc import Mapping
from datetime import UTC, datetime
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from orbita.core.config import settings
from orbita.core.db import new_uuid_str
from orbita.core.errors import NotFound
from orbita.modules.analytics.service import AnalyticsService
from orbita.modules.billing import domain
from orbita.modules.billing.adapters.fake import FakePaymentGateway
from orbita.modules.billing.adapters.mercadopago import MercadoPagoGateway
from orbita.modules.billing.models import Payment, Subscription
from orbita.modules.billing.ports import PaymentGateway, WebhookEvent
from orbita.modules.billing.repository import BillingRepository
from orbita.modules.billing.schemas import (
    CheckoutOut,
    EntitlementsOut,
    PlanOut,
    SubscriptionOut,
)


def build_gateway() -> PaymentGateway:
    """O gateway vem de `PAYMENT_PROVIDER`; o service não conhece nenhum deles."""
    if settings.payment_provider == "mercadopago":
        return MercadoPagoGateway()
    return FakePaymentGateway()


class BillingService:
    def __init__(self, db: AsyncSession, gateway: PaymentGateway | None = None) -> None:
        self.db = db
        self.repo = BillingRepository(db)
        self.gateway = gateway or build_gateway()
        self.analytics = AnalyticsService(db)

    async def list_plans(self) -> list[PlanOut]:
        plans = await self.repo.list_plans()
        if not plans:
            await self.ensure_plans()
            plans = await self.repo.list_plans()
        return [PlanOut(code=p.code, price_cents=p.price_cents, active=p.active) for p in plans]

    async def ensure_plans(self) -> None:
        """Planos vêm de env: preço é decisão de negócio, não de migração."""
        await self.repo.upsert_plan(domain.PLUS_MONTHLY_CODE, settings.plus_monthly_price_cents)

    async def _state(self, user_id: str) -> domain.SubscriptionState | None:
        subscription = await self.repo.get_subscription(user_id)
        if subscription is None:
            return None
        return domain.SubscriptionState(
            status=subscription.status, current_period_end=subscription.current_period_end
        )

    async def get_entitlements(self, user_id: str) -> EntitlementsOut:
        now = datetime.now(UTC)
        state = await self._state(user_id)
        return EntitlementsOut(
            plan=domain.plan_for(state, now),  # type: ignore[arg-type]
            full_reports=domain.full_reports_for(
                state, now, await self.repo.paid_report_ids(user_id)
            ),
            advanced_insights=domain.has_advanced_insights(state, now),
        )

    async def has_advanced_insights(self, user_id: str) -> bool:
        return domain.has_advanced_insights(await self._state(user_id), datetime.now(UTC))

    async def can_access_full_report(self, user_id: str, report_id: str) -> bool:
        return domain.can_access_full_report(
            await self._state(user_id),
            datetime.now(UTC),
            report_id,
            await self.repo.paid_report_ids(user_id),
        )

    async def get_subscription(self, user_id: str) -> SubscriptionOut:
        subscription = await self.repo.get_subscription(user_id)
        if subscription is None:
            return SubscriptionOut(status=None, current_period_end=None, plan_code=None)
        plan = await self.repo.get_plan(domain.PLUS_MONTHLY_CODE)
        return SubscriptionOut(
            status=subscription.status,
            current_period_end=subscription.current_period_end,
            plan_code=plan.code if plan else None,
        )

    async def start_subscription_checkout(self, user_id: str, payer_email: str) -> CheckoutOut:
        await self.ensure_plans()
        checkout = await self.gateway.create_subscription_checkout(
            user_id=user_id, payer_email=payer_email, plan_code=domain.PLUS_MONTHLY_CODE
        )
        return CheckoutOut(checkout_url=checkout.checkout_url)

    async def start_one_off_checkout(
        self, user_id: str, payer_email: str, report_id: str
    ) -> CheckoutOut:
        checkout = await self.gateway.create_one_off_checkout(
            user_id=user_id,
            payer_email=payer_email,
            report_id=report_id,
            amount_cents=settings.full_report_price_cents,
        )
        return CheckoutOut(checkout_url=checkout.checkout_url)

    async def cancel_subscription(self, user_id: str) -> SubscriptionOut:
        subscription = await self.repo.get_subscription(user_id)
        if subscription is None:
            raise NotFound("Você não tem assinatura ativa.")
        await self.gateway.cancel_subscription(provider_ref=subscription.provider_ref)
        subscription.status = domain.STATUS_CANCELED
        await self.db.flush()
        await self.analytics.record(user_id, "subscription_canceled")
        return await self.get_subscription(user_id)

    async def cancel_subscription_if_any(self, user_id: str) -> None:
        """Usado ao apagar a conta: nunca deixar cobrança rodando."""
        subscription = await self.repo.get_subscription(user_id)
        if subscription is None:
            return
        await self.gateway.cancel_subscription(provider_ref=subscription.provider_ref)
        subscription.status = domain.STATUS_CANCELED
        await self.db.flush()

    async def handle_webhook(self, payload: Mapping[str, Any], headers: Mapping[str, str]) -> bool:
        """A liberação acontece só aqui. Idempotente por `provider_ref`."""
        event = await self.gateway.parse_webhook(payload=payload, headers=headers)
        if event is None:
            return False  # aviso que não muda acesso
        if event.kind == "one_off_paid":
            return await self._handle_one_off(event)
        return await self._handle_subscription(event)

    async def _handle_one_off(self, event: WebhookEvent) -> bool:
        if await self.repo.get_payment_by_ref(event.provider_ref):
            return False  # webhook repetido: nada a fazer
        await self.repo.add_payment(
            Payment(
                id=new_uuid_str(),
                user_id=event.user_id,
                report_id=event.report_id,
                provider=self.gateway.name,
                provider_ref=event.provider_ref,
                status="paid",
                amount_cents=event.amount_cents,
            )
        )
        await self.analytics.record(event.user_id, "one_off_report_purchased")
        return True

    async def _handle_subscription(self, event: WebhookEvent) -> bool:
        await self.ensure_plans()
        plan = await self.repo.get_plan(domain.PLUS_MONTHLY_CODE)
        if plan is None:  # pragma: no cover - ensure_plans acabou de criar
            raise NotFound("Plano não encontrado.")

        subscription = await self.repo.get_subscription_by_ref(event.provider_ref)
        status = {
            "subscription_paid": domain.STATUS_ACTIVE,
            "subscription_past_due": domain.STATUS_PAST_DUE,
            "subscription_canceled": domain.STATUS_CANCELED,
        }[event.kind]

        if subscription is None:
            await self.repo.add_subscription(
                Subscription(
                    id=new_uuid_str(),
                    user_id=event.user_id,
                    plan_id=plan.id,
                    provider=self.gateway.name,
                    provider_ref=event.provider_ref,
                    status=status,
                    current_period_end=event.current_period_end,
                )
            )
            await self.analytics.record(event.user_id, "subscription_started")
            return True

        if subscription.status == status and event.kind != "subscription_paid":
            return False  # mesmo estado: webhook repetido
        subscription.status = status
        if event.current_period_end:
            subscription.current_period_end = event.current_period_end
        await self.db.flush()
        return True
