"""Regras puras do registro diário. Sem IO, sem FastAPI, sem SQLAlchemy.

A principal é: registrar sangramento de fluxo abre ou estende um período,
para que a pessoa não precise marcar a menstruação em dois lugares.
"""

from dataclasses import dataclass
from datetime import date, timedelta

# Manchas não abrem ciclo: só fluxo de verdade.
FLOW_BLEEDING: frozenset[str] = frozenset({"light", "medium", "heavy"})
NO_FLOW_BLEEDING: frozenset[str] = frozenset({"none", "spotting"})
# Até esta distância em dias, o dia registrado entra no período existente.
PERIOD_CONTIGUITY_DAYS = 1


@dataclass(frozen=True, slots=True)
class PeriodSpan:
    """Período como o domínio enxerga: só id e datas."""

    id: str
    start_date: date
    end_date: date | None


@dataclass(frozen=True, slots=True)
class PeriodChange:
    """O que fazer depois de registrar sangramento em um dia."""

    action: str  # "none" | "create" | "extend_end" | "move_start"
    period_id: str | None = None
    start_date: date | None = None
    end_date: date | None = None


def is_flow(bleeding: str | None) -> bool:
    return bleeding in FLOW_BLEEDING


def covers(period: PeriodSpan, day: date) -> bool:
    end = period.end_date or period.start_date
    return period.start_date <= day <= end


def period_change_for_bleeding(
    day: date, bleeding: str | None, periods: list[PeriodSpan]
) -> PeriodChange:
    """Decide se o dia abre um período novo, estende um existente ou não muda nada."""
    if not is_flow(bleeding):
        return PeriodChange(action="none")

    for period in periods:
        if covers(period, day):
            return PeriodChange(action="none", period_id=period.id)

    gap = timedelta(days=PERIOD_CONTIGUITY_DAYS)
    for period in periods:
        end = period.end_date or period.start_date
        if end < day <= end + gap:
            return PeriodChange(action="extend_end", period_id=period.id, end_date=day)
        if period.start_date - gap <= day < period.start_date:
            return PeriodChange(action="move_start", period_id=period.id, start_date=day)

    return PeriodChange(action="create", start_date=day, end_date=day)
