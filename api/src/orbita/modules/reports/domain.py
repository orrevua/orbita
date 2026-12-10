"""Regras puras do relatório: o que cada versão mostra."""

MEDICAL_DISCLAIMER = (
    "As previsões são estimativas e não servem como método contraceptivo nem "
    "substituem acompanhamento profissional."
)

KIND_BASIC = "basic"
KIND_FULL = "full"

ACCESS_FREE = "free"
ACCESS_SUBSCRIPTION = "subscription"
ACCESS_ONE_OFF = "one_off"

STATUS_READY = "ready"
STATUS_PENDING_PAYMENT = "pending_payment"

MAX_PERIOD_DAYS = 400


def access_for(kind: str, has_subscription: bool) -> str:
    """Como este relatório é pago: de graça, pela assinatura ou avulso."""
    if kind == KIND_BASIC:
        return ACCESS_FREE
    return ACCESS_SUBSCRIPTION if has_subscription else ACCESS_ONE_OFF


def status_for(kind: str, can_access_full: bool) -> str:
    """Relatório completo só fica `ready` quando há assinatura ou compra."""
    if kind == KIND_BASIC:
        return STATUS_READY
    return STATUS_READY if can_access_full else STATUS_PENDING_PAYMENT
