"""Casos de uso de ciclo: tela "Hoje" e calendário, adaptados à etapa."""

from calendar import monthrange
from datetime import date, timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from orbita.core.errors import ValidationError
from orbita.modules.cycles import domain
from orbita.modules.cycles.schemas import (
    CalendarDayOut,
    CalendarOut,
    CycleStatsOut,
    FertilityPredictionOut,
    PhaseOut,
    PredictionOut,
    TodayOut,
)
from orbita.modules.profile.service import ProfileService
from orbita.modules.tracking.service import TrackingService

# Texto curto do foco de cada etapa na tela "Hoje" (a copy completa vive no front).
FOCUS_BY_STAGE: dict[str, str] = {
    "first_cycles": "aprender",
    "cycling": "ciclo",
    "hormonal_contraception": "registro",
    "perimenopause": "sintomas",
    "menopause": "sintomas",
    "other": "registro",
}
DEFAULT_FOCUS = "registro"

NOTICE_FIRST_CYCLES = "primeiros_ciclos_irregularidade_esperada"
NOTICE_MENOPAUSE_BLEEDING = "menopausa_sangramento"
NOTICE_CYCLE_OUT_OF_RANGE = "ciclo_fora_da_faixa"
NOTICE_PERIMENOPAUSE_VARIABILITY = "perimenopausa_variabilidade"


class CyclesService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.tracking = TrackingService(db)
        self.profile = ProfileService(db)

    async def today(self, user_id: str, day: date) -> TodayOut:
        profile = await self.profile.get(user_id)
        life_stage = profile.life_stage or "cycling"
        periods = await self.tracking.period_spans(user_id)
        spans = [domain.PeriodSpan(p.id, p.start_date, p.end_date) for p in periods]
        stats = domain.compute_stats(spans, life_stage)

        prediction = domain.predict(
            spans,
            stats,
            life_stage=life_stage,
            contraception=profile.contraception,
            fertility_enabled=profile.fertility_enabled,
            predictions_enabled=profile.predictions_enabled,
        )
        recent = domain.has_recent_cycles(day, spans)
        show_phases = domain.shows_phases(life_stage, profile.predictions_enabled, recent)
        phase = domain.phase_for(day, spans, stats) if show_phases else None
        log = await self.tracking.get_log(user_id, day)

        notices: list[str] = []
        if life_stage == "first_cycles":
            notices.append(NOTICE_FIRST_CYCLES)
        if domain.warns_about_bleeding(life_stage, log.bleeding if log else None):
            notices.append(NOTICE_MENOPAUSE_BLEEDING)
        if stats.out_of_typical_range and show_phases:
            notices.append(NOTICE_CYCLE_OUT_OF_RANGE)
        if life_stage == "perimenopause" and domain.perimenopause_variability(stats):
            notices.append(NOTICE_PERIMENOPAUSE_VARIABILITY)

        return TodayOut(
            date=day,
            life_stage=profile.life_stage,
            focus=FOCUS_BY_STAGE.get(life_stage, DEFAULT_FOCUS),
            cycle_day=domain.cycle_day(day, spans) if show_phases else None,
            phase=PhaseOut(phase=phase.phase, cycle_day=phase.cycle_day) if phase else None,  # type: ignore[arg-type]
            stats=_stats_out(stats) if show_phases or prediction else None,
            prediction=_prediction_out(prediction),
            months_since_last_period=(
                domain.months_since_last_period(day, spans) if life_stage == "menopause" else None
            ),
            has_log_today=log is not None,
            notices=notices,
            show_medical_disclaimer=prediction is not None,
        )

    async def stats_for(self, user_id: str) -> CycleStatsOut:
        """Estatísticas de ciclo. Usado por insights e relatórios."""
        profile = await self.profile.get(user_id)
        spans = await self._spans(user_id)
        return _stats_out(domain.compute_stats(spans, profile.life_stage or "cycling"))

    async def phases_by_date(self, user_id: str, start: date, end: date) -> dict[date, str]:
        """Fase do ciclo de cada dia do intervalo, quando a etapa tem fases.

        Existe aqui para que insights e reports não importem o domínio de ciclos
        direto: entre módulos, só o service é público.
        """
        profile = await self.profile.get(user_id)
        life_stage = profile.life_stage or "cycling"
        spans = await self._spans(user_id)
        if not domain.shows_phases(
            life_stage, profile.predictions_enabled, domain.has_recent_cycles(end, spans)
        ):
            return {}
        stats = domain.compute_stats(spans, life_stage)

        phases: dict[date, str] = {}
        current = start
        while current <= end:
            phase = domain.phase_for(current, spans, stats)
            if phase is not None:
                phases[current] = phase.phase
            current += timedelta(days=1)
        return phases

    async def _spans(self, user_id: str) -> list[domain.PeriodSpan]:
        periods = await self.tracking.period_spans(user_id)
        return [domain.PeriodSpan(p.id, p.start_date, p.end_date) for p in periods]

    async def calendar(self, user_id: str, month: str) -> CalendarOut:
        start, end = _month_range(month)
        profile = await self.profile.get(user_id)
        life_stage = profile.life_stage or "cycling"
        periods = await self.tracking.period_spans(user_id)
        spans = [domain.PeriodSpan(p.id, p.start_date, p.end_date) for p in periods]
        stats = domain.compute_stats(spans, life_stage)
        prediction = domain.predict(
            spans,
            stats,
            life_stage=life_stage,
            contraception=profile.contraception,
            fertility_enabled=profile.fertility_enabled,
            predictions_enabled=profile.predictions_enabled,
        )
        show_phases = domain.shows_phases(
            life_stage, profile.predictions_enabled, domain.has_recent_cycles(end, spans)
        )
        shows_fertility = profile.fertility_enabled and prediction is not None

        summaries = {s.date: s for s in await self.tracking.list_log_summaries(user_id, start, end)}

        days: list[CalendarDayOut] = []
        current = start
        while current <= end:
            summary = summaries.get(current)
            phase = domain.phase_for(current, spans, stats) if show_phases else None
            days.append(
                CalendarDayOut(
                    date=current,
                    in_period=any(domain.covers_day(p, current) for p in spans),
                    predicted_period=_is_predicted_period(prediction, current),
                    has_log=summary is not None,
                    bleeding=summary.bleeding if summary else None,
                    pain_level=summary.pain_level if summary else None,
                    phase=phase.phase if phase else None,  # type: ignore[arg-type]
                    fertile=_is_fertile(prediction, current) if shows_fertility else None,
                )
            )
            current += timedelta(days=1)

        return CalendarOut(
            month=month,
            days=days,
            shows_phases=show_phases,
            shows_fertility=shows_fertility,
            show_medical_disclaimer=prediction is not None,
        )


def _stats_out(stats: domain.CycleStats) -> CycleStatsOut:
    return CycleStatsOut(
        cycle_length_days=stats.cycle_length_days,
        period_length_days=stats.period_length_days,
        completed_cycles=stats.completed_cycles,
        stdev_days=stats.stdev_days,
        is_regular=stats.is_regular,
        confidence=stats.confidence,  # type: ignore[arg-type]
        out_of_typical_range=stats.out_of_typical_range,
    )


def _prediction_out(
    prediction: domain.Prediction | None,
) -> FertilityPredictionOut | PredictionOut | None:
    if prediction is None:
        return None
    base = PredictionOut(
        next_period_start=prediction.next_period_start,
        next_period_end=prediction.next_period_end,
        confidence=prediction.confidence,  # type: ignore[arg-type]
    )
    if prediction.ovulation_date is None:
        return base
    return FertilityPredictionOut(
        **base.model_dump(),
        ovulation_date=prediction.ovulation_date,
        ovulation_margin_days=prediction.ovulation_margin_days or domain.OVULATION_MARGIN_DAYS,
        fertile_window_start=prediction.fertile_window_start,  # type: ignore[arg-type]
        fertile_window_end=prediction.fertile_window_end,  # type: ignore[arg-type]
    )


def _is_predicted_period(prediction: domain.Prediction | None, day: date) -> bool:
    if prediction is None:
        return False
    return prediction.next_period_start <= day <= prediction.next_period_end


def _is_fertile(prediction: domain.Prediction | None, day: date) -> bool:
    if prediction is None or prediction.fertile_window_start is None:
        return False
    return prediction.fertile_window_start <= day <= (prediction.fertile_window_end or day)


def _month_range(month: str) -> tuple[date, date]:
    try:
        year, month_number = (int(part) for part in month.split("-"))
        start = date(year, month_number, 1)
    except ValueError as error:
        raise ValidationError("Use o formato AAAA-MM para o mês.") from error
    return start, date(year, month_number, monthrange(year, month_number)[1])
