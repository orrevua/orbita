"""Relatório para a consulta: básico gratuito e completo pago."""

from sqlalchemy.ext.asyncio import AsyncSession

from orbita.core.db import new_uuid_str
from orbita.core.errors import NotFound, PaymentRequired, ValidationError
from orbita.modules.analytics.service import AnalyticsService
from orbita.modules.billing.service import BillingService
from orbita.modules.insights.schemas import LabeledCount
from orbita.modules.insights.service import InsightsService
from orbita.modules.profile.service import ProfileService
from orbita.modules.reports import domain
from orbita.modules.reports.models import Report
from orbita.modules.reports.repository import ReportRepository
from orbita.modules.reports.schemas import (
    NoteLine,
    PeriodLine,
    ReportContentOut,
    ReportIn,
    ReportSummaryOut,
)
from orbita.modules.tracking.service import TrackingService

TOP_SYMPTOMS_IN_BASIC = 3


class ReportsService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repo = ReportRepository(db)
        self.insights = InsightsService(db)
        self.tracking = TrackingService(db)
        self.profile = ProfileService(db)
        self.billing = BillingService(db)
        self.analytics = AnalyticsService(db)

    async def list_reports(self, user_id: str) -> list[ReportSummaryOut]:
        return [_summary(report) for report in await self.repo.list_for_user(user_id)]

    async def create(self, user_id: str, payload: ReportIn) -> ReportSummaryOut:
        if payload.period_end < payload.period_start:
            raise ValidationError("A data final precisa vir depois da inicial.")
        if (payload.period_end - payload.period_start).days > domain.MAX_PERIOD_DAYS:
            raise ValidationError("Escolha um período de até pouco mais de um ano.")

        entitlements = await self.billing.get_entitlements(user_id)
        has_subscription = entitlements.plan == "plus"
        report = await self.repo.add(
            Report(
                id=new_uuid_str(),
                user_id=user_id,
                kind=payload.kind,
                period_start=payload.period_start,
                period_end=payload.period_end,
                access=domain.access_for(payload.kind, has_subscription),
                status=domain.status_for(payload.kind, has_subscription),
            )
        )
        await self.analytics.record(user_id, "report_generated")
        return _summary(report)

    async def get_content(
        self, user_id: str, report_id: str, *, include_notes: bool, questions: str | None
    ) -> ReportContentOut:
        report = await self.repo.get(user_id, report_id)
        if report is None:
            raise NotFound("Esse relatório não está na sua conta.")

        if report.kind == domain.KIND_FULL:
            if not await self.billing.can_access_full_report(user_id, report_id):
                raise PaymentRequired(
                    "O relatório completo faz parte do Órbita Plus ou pode ser comprado avulso."
                )
            if report.status != domain.STATUS_READY:
                report.status = domain.STATUS_READY
                await self.db.flush()

        return await self._build(report, include_notes=include_notes, questions=questions)

    async def _build(
        self, report: Report, *, include_notes: bool, questions: str | None
    ) -> ReportContentOut:
        user_id = report.user_id
        start, end = report.period_start, report.period_end
        profile = await self.profile.get(user_id)
        insights = await self.insights.get(user_id, start, end)
        logs = await self.tracking.list_logs(user_id, start, end)
        periods = [
            PeriodLine(start_date=p.start_date, end_date=p.end_date)
            for p in await self.tracking.list_periods(user_id)
            if p.start_date <= end and (p.end_date or p.start_date) >= start
        ]
        points = await self.insights.log_points(user_id, start, end)
        symptom_labels, _ = await self.insights.labels()
        display_name = await self._display_name(user_id)

        content = ReportContentOut(
            id=report.id,
            kind=report.kind,  # type: ignore[arg-type]
            status=report.status,
            display_name=display_name,
            period_start=start,
            period_end=end,
            life_stage=profile.life_stage,
            contraception=profile.contraception,
            days_logged=insights.days_logged,
            cycle_length_days=insights.cycle.cycle_length_days,
            cycle_regular=insights.cycle.is_regular,
            cycle_confidence=insights.cycle.confidence,
            periods=periods,
            top_symptoms=[
                symptom_labels.get(item.slug, item.slug)
                for item in insights.symptoms[:TOP_SYMPTOMS_IN_BASIC]
            ],
            medical_disclaimer=domain.MEDICAL_DISCLAIMER,
        )
        if report.kind == domain.KIND_BASIC:
            return content

        from orbita.modules.insights.domain import medications_used

        return content.model_copy(
            update={
                "days_with_pain": insights.days_with_pain,
                "average_pain": insights.average_pain,
                "max_pain": insights.max_pain,
                "pain_curve": insights.pain_curve,
                "pain_by_location": insights.pain_by_location,
                "pain_by_phase": insights.pain_by_phase,
                "symptoms": insights.symptoms,
                "symptoms_by_phase": insights.symptoms_by_phase,
                "medications": [
                    LabeledCount(slug=name, label_pt=name, count=count)
                    for name, count in medications_used(points)
                ],
                # Notas só entram se a pessoa marcar para incluir.
                "notes": (
                    [
                        NoteLine(date=log.date, text=log.notes)
                        for log in logs
                        if include_notes and log.notes
                    ]
                    if include_notes
                    else None
                ),
                "questions": questions,
            }
        )

    async def _display_name(self, user_id: str) -> str:
        from orbita.modules.auth.service import AuthService

        user = await AuthService(self.db).get_user(user_id)
        return user.display_name if user else ""


def _summary(report: Report) -> ReportSummaryOut:
    return ReportSummaryOut(
        id=report.id,
        kind=report.kind,  # type: ignore[arg-type]
        period_start=report.period_start,
        period_end=report.period_end,
        access=report.access,
        status=report.status,
        created_at=report.created_at,
    )
