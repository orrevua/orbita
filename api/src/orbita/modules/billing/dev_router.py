"""Atalho de pagamento para desenvolvimento: paga o checkout falso sem gateway.

Só existe com `ORBITA_ENV` local ou test e `PAYMENT_PROVIDER=fake` — `routes.py`
nem registra este router fora disso. O adapter `fake` aponta o `checkout_url` para
cá, então o botão de assinar do app faz o caminho inteiro em dev: redirect,
webhook assinado e liberação pelo mesmo `handle_webhook` da produção. Assim o
acesso pago nunca é liberado por um caminho que só existe no dev.
"""

from fastapi import APIRouter
from fastapi.responses import RedirectResponse

from orbita.core.config import settings
from orbita.core.deps import CurrentUserDep, Db
from orbita.core.errors import NotFound
from orbita.modules.billing.adapters.fake import signature_for
from orbita.modules.billing.service import BillingService

router = APIRouter(tags=["dev"], include_in_schema=False)

SUBSCRIPTION_PREFIX = "sub_"
ONE_OFF_PREFIX = "one_"
ONE_OFF_PARTS = 3


DEV_ENVS = ("local", "test")


def is_enabled() -> bool:
    return settings.env in DEV_ENVS and settings.payment_provider == "fake"


@router.get("/dev/billing/pay")
async def pay(ref: str, db: Db, user: CurrentUserDep) -> RedirectResponse:
    """Simula o gateway avisando que o checkout `ref` foi pago.

    Sem CSRF de propósito: é o alvo de um redirect, como o retorno de um
    gateway de verdade. O `user_id` vem da sessão, nunca da query.
    """
    if not is_enabled():  # pragma: no cover - o router nem é registrado
        raise NotFound("Rota indisponível.")

    payload: dict[str, object] = {"provider_ref": ref, "user_id": user.id}
    if ref.startswith(SUBSCRIPTION_PREFIX):
        payload["kind"] = "subscription_paid"
        payload["amount_cents"] = settings.plus_monthly_price_cents
    elif ref.startswith(ONE_OFF_PREFIX):
        parts = ref.split("_")
        if len(parts) != ONE_OFF_PARTS:
            raise NotFound("Checkout desconhecido.")
        payload["kind"] = "one_off_paid"
        payload["report_id"] = parts[1]
        payload["amount_cents"] = int(parts[2])
    else:
        raise NotFound("Checkout desconhecido.")

    await BillingService(db).handle_webhook(payload, {"x-signature": signature_for(ref)})
    return RedirectResponse(settings.checkout_return_url, status_code=303)
