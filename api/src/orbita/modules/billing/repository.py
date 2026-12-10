"""Banco do módulo billing."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from orbita.modules.billing.models import Payment, Plan, Subscription


class BillingRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_plan(self, code: str) -> Plan | None:
        result = await self.db.execute(select(Plan).where(Plan.code == code))
        return result.scalar_one_or_none()

    async def list_plans(self) -> list[Plan]:
        result = await self.db.execute(select(Plan).where(Plan.active.is_(True)))
        return list(result.scalars().all())

    async def upsert_plan(self, code: str, price_cents: int) -> Plan:
        plan = await self.get_plan(code)
        if plan is None:
            from orbita.core.db import new_uuid_str

            plan = Plan(id=new_uuid_str(), code=code, price_cents=price_cents)
            self.db.add(plan)
        else:
            plan.price_cents = price_cents
        await self.db.flush()
        return plan

    async def get_subscription(self, user_id: str) -> Subscription | None:
        result = await self.db.execute(
            select(Subscription)
            .where(Subscription.user_id == user_id)
            .order_by(Subscription.created_at.desc())
            .limit(1)
        )
        return result.scalar_one_or_none()

    async def get_subscription_by_ref(self, provider_ref: str) -> Subscription | None:
        result = await self.db.execute(
            select(Subscription).where(Subscription.provider_ref == provider_ref)
        )
        return result.scalar_one_or_none()

    async def add_subscription(self, subscription: Subscription) -> Subscription:
        self.db.add(subscription)
        await self.db.flush()
        return subscription

    async def get_payment_by_ref(self, provider_ref: str) -> Payment | None:
        result = await self.db.execute(select(Payment).where(Payment.provider_ref == provider_ref))
        return result.scalar_one_or_none()

    async def add_payment(self, payment: Payment) -> Payment:
        self.db.add(payment)
        await self.db.flush()
        return payment

    async def paid_report_ids(self, user_id: str) -> list[str]:
        result = await self.db.execute(
            select(Payment.report_id).where(
                Payment.user_id == user_id,
                Payment.status == "paid",
                Payment.report_id.is_not(None),
            )
        )
        return [row for row in result.scalars().all() if row]
