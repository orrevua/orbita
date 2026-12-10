"""Regras puras de cobrança: entitlements e ciclo de vida da assinatura."""

from dataclasses import dataclass
from datetime import datetime

PLAN_FREE = "free"
PLAN_PLUS = "plus"
PLUS_MONTHLY_CODE = "plus_monthly"

STATUS_ACTIVE = "active"
STATUS_PAST_DUE = "past_due"
STATUS_CANCELED = "canceled"

UNLIMITED = "unlimited"


@dataclass(frozen=True, slots=True)
class SubscriptionState:
    status: str
    current_period_end: datetime | None


def subscription_grants_access(state: SubscriptionState | None, now: datetime) -> bool:
    """`past_due` mantém o acesso até o fim do período já pago; depois cai para free."""
    if state is None:
        return False
    if state.status == STATUS_ACTIVE:
        return True
    if state.status == STATUS_PAST_DUE:
        return state.current_period_end is not None and state.current_period_end > now
    if state.status == STATUS_CANCELED:
        # Cancelou: segue com acesso até o fim do período pago.
        return state.current_period_end is not None and state.current_period_end > now
    return False


def plan_for(state: SubscriptionState | None, now: datetime) -> str:
    return PLAN_PLUS if subscription_grants_access(state, now) else PLAN_FREE


def full_reports_for(
    state: SubscriptionState | None, now: datetime, paid_report_ids: list[str]
) -> str | list[str]:
    """Assinante tem relatório completo sem limite; sem assinatura, só os comprados."""
    if subscription_grants_access(state, now):
        return UNLIMITED
    return paid_report_ids


def has_advanced_insights(state: SubscriptionState | None, now: datetime) -> bool:
    # TODO(open-question): o que exatamente separa free de Plus além do relatório completo.
    return subscription_grants_access(state, now)


def can_access_full_report(
    state: SubscriptionState | None, now: datetime, report_id: str, paid_report_ids: list[str]
) -> bool:
    if subscription_grants_access(state, now):
        return True
    return report_id in paid_report_ids
