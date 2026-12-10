"""Regras de ciclo e de etapa da vida. Funções puras, sem IO.

Estas funções são a referência do produto: quando o app nativo for local-first,
elas serão portadas para TypeScript e validadas com os mesmos fixtures de
`api/tests/fixtures/domain/`.

Vocabulário (seção 5.1 da spec): **etapa** é etapa da vida; **fase** é fase do ciclo.
"""

from dataclasses import dataclass
from datetime import date, timedelta
from itertools import pairwise
from statistics import pstdev

# --- constantes nomeadas -----------------------------------------------------

DEFAULT_CYCLE_LENGTH_DAYS = 28
DEFAULT_PERIOD_LENGTH_DAYS = 5
MAX_CYCLES_IN_AVERAGE = 6
MIN_CYCLES_FOR_CONFIDENCE = 2
REGULAR_STDEV_MAX_DAYS = 3.0
TYPICAL_CYCLE_MIN_DAYS = 21
TYPICAL_CYCLE_MAX_DAYS = 45
LUTEAL_PHASE_DAYS = 14
OVULATION_MARGIN_DAYS = 1
FERTILE_DAYS_BEFORE_OVULATION = 5
FERTILE_DAYS_AFTER_OVULATION = 1
# Acima disto, um "ciclo" é na verdade um intervalo sem registro: não entra na média.
MAX_PLAUSIBLE_CYCLE_DAYS = 90
# Perimenopausa: a variabilidade importa mais que a média.
PERIMENOPAUSE_VARIABILITY_MIN_DAYS = 7

LIFE_STAGES_WITH_PHASES: frozenset[str] = frozenset(
    {"first_cycles", "cycling", "perimenopause", "other"}
)
LIFE_STAGES_ALWAYS_LOW_CONFIDENCE: frozenset[str] = frozenset({"first_cycles", "perimenopause"})
WITHDRAWAL_BLEED_METHODS: frozenset[str] = frozenset({"pill", "ring", "patch"})

PHASE_MENSTRUAL = "menstrual"
PHASE_FOLLICULAR = "follicular"
PHASE_OVULATORY = "ovulatory"
PHASE_LUTEAL = "luteal"

CONFIDENCE_LOW = "low"
CONFIDENCE_MEDIUM = "medium"
CONFIDENCE_HIGH = "high"


@dataclass(frozen=True, slots=True)
class PeriodSpan:
    id: str
    start_date: date
    end_date: date | None


@dataclass(frozen=True, slots=True)
class CycleStats:
    cycle_length_days: int
    period_length_days: int
    completed_cycles: int
    stdev_days: float | None
    is_regular: bool | None
    confidence: str
    out_of_typical_range: bool


@dataclass(frozen=True, slots=True)
class Prediction:
    next_period_start: date
    next_period_end: date
    confidence: str
    ovulation_date: date | None = None
    ovulation_margin_days: int | None = None
    fertile_window_start: date | None = None
    fertile_window_end: date | None = None


@dataclass(frozen=True, slots=True)
class PhaseInfo:
    phase: str
    cycle_day: int


# --- estatísticas base -------------------------------------------------------


def sorted_periods(periods: list[PeriodSpan]) -> list[PeriodSpan]:
    return sorted(periods, key=lambda p: p.start_date)


def cycle_lengths(periods: list[PeriodSpan]) -> list[int]:
    """Distância entre inícios consecutivos, ignorando buracos implausíveis."""
    ordered = sorted_periods(periods)
    lengths: list[int] = []
    for previous, current in pairwise(ordered):
        days = (current.start_date - previous.start_date).days
        if 0 < days <= MAX_PLAUSIBLE_CYCLE_DAYS:
            lengths.append(days)
    return lengths


def period_lengths(periods: list[PeriodSpan]) -> list[int]:
    return [(p.end_date - p.start_date).days + 1 for p in periods if p.end_date is not None]


def compute_stats(periods: list[PeriodSpan], life_stage: str) -> CycleStats:
    lengths = cycle_lengths(periods)[-MAX_CYCLES_IN_AVERAGE:]
    durations = period_lengths(periods)[-MAX_CYCLES_IN_AVERAGE:]

    cycle_length = round(sum(lengths) / len(lengths)) if lengths else DEFAULT_CYCLE_LENGTH_DAYS
    period_length = (
        round(sum(durations) / len(durations)) if durations else DEFAULT_PERIOD_LENGTH_DAYS
    )
    stdev = round(pstdev(lengths), 1) if len(lengths) >= MIN_CYCLES_FOR_CONFIDENCE else None
    is_regular = None if stdev is None else stdev <= REGULAR_STDEV_MAX_DAYS

    if len(lengths) < MIN_CYCLES_FOR_CONFIDENCE or life_stage in LIFE_STAGES_ALWAYS_LOW_CONFIDENCE:
        confidence = CONFIDENCE_LOW
    elif is_regular:
        confidence = CONFIDENCE_HIGH
    else:
        confidence = CONFIDENCE_MEDIUM

    out_of_range = any(
        length < TYPICAL_CYCLE_MIN_DAYS or length > TYPICAL_CYCLE_MAX_DAYS for length in lengths
    )

    return CycleStats(
        cycle_length_days=cycle_length,
        period_length_days=period_length,
        completed_cycles=len(lengths),
        stdev_days=stdev,
        is_regular=is_regular,
        confidence=confidence,
        out_of_typical_range=out_of_range,
    )


# --- regras por etapa --------------------------------------------------------


def predicts_period(life_stage: str, contraception: str, predictions_enabled: bool) -> bool:
    """Quem recebe previsão de menstruação, por etapa (tabela da seção 6.6)."""
    if life_stage in ("first_cycles", "cycling", "perimenopause"):
        return True
    if life_stage == "hormonal_contraception":
        # Só métodos com pausa têm sangramento de privação previsível.
        return contraception in WITHDRAWAL_BLEED_METHODS
    if life_stage == "other":
        return predictions_enabled
    return False  # menopause


def shows_phases(life_stage: str, predictions_enabled: bool, has_recent_cycles: bool) -> bool:
    if life_stage == "perimenopause":
        return has_recent_cycles
    if life_stage == "other":
        return predictions_enabled
    return life_stage in LIFE_STAGES_WITH_PHASES


def warns_about_bleeding(life_stage: str, bleeding: str | None) -> bool:
    """Na pós-menopausa, qualquer sangramento merece um aviso gentil."""
    return life_stage == "menopause" and bleeding is not None and bleeding != "none"


# --- previsão e fases --------------------------------------------------------


def predict(
    periods: list[PeriodSpan],
    stats: CycleStats,
    *,
    life_stage: str,
    contraception: str,
    fertility_enabled: bool,
    predictions_enabled: bool,
) -> Prediction | None:
    """Próxima menstruação e, só com o módulo ligado, ovulação e janela fértil."""
    if not predicts_period(life_stage, contraception, predictions_enabled):
        return None
    ordered = sorted_periods(periods)
    if not ordered:
        return None

    last_start = ordered[-1].start_date
    next_start = last_start + timedelta(days=stats.cycle_length_days)
    next_end = next_start + timedelta(days=stats.period_length_days - 1)

    if not fertility_enabled:
        return Prediction(
            next_period_start=next_start, next_period_end=next_end, confidence=stats.confidence
        )

    ovulation = next_start - timedelta(days=LUTEAL_PHASE_DAYS)
    return Prediction(
        next_period_start=next_start,
        next_period_end=next_end,
        confidence=stats.confidence,
        ovulation_date=ovulation,
        ovulation_margin_days=OVULATION_MARGIN_DAYS,
        fertile_window_start=ovulation - timedelta(days=FERTILE_DAYS_BEFORE_OVULATION),
        fertile_window_end=ovulation + timedelta(days=FERTILE_DAYS_AFTER_OVULATION),
    )


def cycle_day(day: date, periods: list[PeriodSpan]) -> int | None:
    ordered = [p for p in sorted_periods(periods) if p.start_date <= day]
    if not ordered:
        return None
    return (day - ordered[-1].start_date).days + 1


def phase_for(day: date, periods: list[PeriodSpan], stats: CycleStats) -> PhaseInfo | None:
    """Fase do ciclo no dia, a partir do último início de menstruação."""
    current_day = cycle_day(day, periods)
    if current_day is None:
        return None
    if current_day > MAX_PLAUSIBLE_CYCLE_DAYS:
        return None

    ovulation_day = stats.cycle_length_days - LUTEAL_PHASE_DAYS
    if current_day <= stats.period_length_days:
        phase = PHASE_MENSTRUAL
    elif current_day < ovulation_day - OVULATION_MARGIN_DAYS:
        phase = PHASE_FOLLICULAR
    elif current_day <= ovulation_day + OVULATION_MARGIN_DAYS:
        phase = PHASE_OVULATORY
    else:
        phase = PHASE_LUTEAL
    return PhaseInfo(phase=phase, cycle_day=current_day)


def months_since_last_period(day: date, periods: list[PeriodSpan]) -> int | None:
    """Usado na pós-menopausa: "meses desde a última menstruação"."""
    ordered = sorted_periods(periods)
    if not ordered:
        return None
    last = ordered[-1].start_date
    return max(0, (day.year - last.year) * 12 + day.month - last.month)


def has_recent_cycles(day: date, periods: list[PeriodSpan], within_days: int = 180) -> bool:
    ordered = sorted_periods(periods)
    if not ordered:
        return False
    return (day - ordered[-1].start_date).days <= within_days


def perimenopause_variability(stats: CycleStats) -> bool:
    """Na perimenopausa, mostrar a variação importa mais do que a média."""
    return stats.stdev_days is not None and stats.stdev_days >= PERIMENOPAUSE_VARIABILITY_MIN_DAYS


def covers_day(period: PeriodSpan, day: date) -> bool:
    """Se o dia está dentro de um período registrado."""
    end = period.end_date or period.start_date
    return period.start_date <= day <= end
