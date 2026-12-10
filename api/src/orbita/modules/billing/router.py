"""HTTP do módulo billing: planos, checkout, assinatura, entitlements e webhook."""

from typing import Any

from fastapi import APIRouter, Body, Request

from orbita.core import rate_limit
from orbita.core.deps import CurrentUserDep, Db
from orbita.modules.billing.schemas import (
    CheckoutOut,
    EntitlementsOut,
    OneOffCheckoutIn,
    PlanOut,
    SubscriptionOut,
    WebhookOut,
)
from orbita.modules.billing.service import BillingService

router = APIRouter(tags=["billing"])

WEBHOOK_LIMIT = 60
WEBHOOK_WINDOW_SECONDS = 60


@router.get("/plans", response_model=list[PlanOut], operation_id="listPlans")
async def list_plans(db: Db) -> list[PlanOut]:
    return await BillingService(db).list_plans()


@router.get("/me/entitlements", response_model=EntitlementsOut, operation_id="getEntitlements")
async def get_entitlements(db: Db, user: CurrentUserDep) -> EntitlementsOut:
    return await BillingService(db).get_entitlements(user.id)


@router.get("/me/subscription", response_model=SubscriptionOut, operation_id="getSubscription")
async def get_subscription(db: Db, user: CurrentUserDep) -> SubscriptionOut:
    return await BillingService(db).get_subscription(user.id)


@router.post(
    "/me/subscription/checkout",
    response_model=CheckoutOut,
    operation_id="startSubscriptionCheckout",
)
async def start_subscription_checkout(db: Db, user: CurrentUserDep) -> CheckoutOut:
    return await BillingService(db).start_subscription_checkout(user.id, user.email)


@router.delete(
    "/me/subscription", response_model=SubscriptionOut, operation_id="cancelSubscription"
)
async def cancel_subscription(db: Db, user: CurrentUserDep) -> SubscriptionOut:
    return await BillingService(db).cancel_subscription(user.id)


@router.post(
    "/me/reports/checkout", response_model=CheckoutOut, operation_id="startOneOffReportCheckout"
)
async def start_one_off_checkout(
    payload: OneOffCheckoutIn, db: Db, user: CurrentUserDep
) -> CheckoutOut:
    return await BillingService(db).start_one_off_checkout(user.id, user.email, payload.report_id)


@router.post("/billing/webhook", response_model=WebhookOut, operation_id="paymentWebhook")
async def payment_webhook(
    request: Request,
    db: Db,
    payload: dict[str, Any] = Body(default_factory=dict),
) -> WebhookOut:
    """Único caminho de liberação de acesso. Nunca liberar pelo redirect de sucesso.

    O corpo é livre porque cada gateway manda o seu: quem entende o formato é o
    adapter. Os headers vão junto porque é neles que vem a assinatura.
    """
    rate_limit.check(
        f"webhook:{request.client.host if request.client else 'desconhecido'}",
        limit=WEBHOOK_LIMIT,
        window_seconds=WEBHOOK_WINDOW_SECONDS,
    )
    headers = {key.lower(): value for key, value in request.headers.items()}
    processed = await BillingService(db).handle_webhook(payload, headers)
    return WebhookOut(processed=processed)
