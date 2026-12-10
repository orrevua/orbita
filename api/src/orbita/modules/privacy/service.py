"""Direitos da titular: exportar tudo e apagar a conta de vez."""

from datetime import UTC, date, datetime

from sqlalchemy.ext.asyncio import AsyncSession

from orbita.core.errors import ValidationError
from orbita.modules.analytics.service import AnalyticsService
from orbita.modules.auth.service import AuthService, CurrentUser
from orbita.modules.billing.service import BillingService
from orbita.modules.consent.service import ConsentService
from orbita.modules.privacy.schemas import ExportOut
from orbita.modules.profile.service import ProfileService
from orbita.modules.reports.service import ReportsService
from orbita.modules.tracking.service import TrackingService

# Janela ampla para varrer todo o histórico de registros no export.
EXPORT_START = date(2000, 1, 1)
EXPORT_YEARS_AHEAD = 2


class PrivacyService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.auth = AuthService(db)
        self.analytics = AnalyticsService(db)
        self.billing = BillingService(db)

    async def export(self, user: CurrentUser) -> ExportOut:
        today = datetime.now(UTC).date()
        end = today.replace(year=today.year + EXPORT_YEARS_AHEAD)
        profile = await ProfileService(self.db).get(user.id)
        history = await ProfileService(self.db).life_stage_history(user.id)
        consents = await ConsentService(self.db).state_out(user.id)
        tracking = TrackingService(self.db)
        logs = await tracking.list_logs(user.id, EXPORT_START, end)
        periods = await tracking.list_periods(user.id)
        reports = await ReportsService(self.db).list_reports(user.id)
        subscription = await self.billing.get_subscription(user.id)
        await self.analytics.record(user.id, "data_exported")
        await self.analytics.audit(user.id, "data_exported", user.id)
        return ExportOut(
            generated_at=datetime.now(UTC).isoformat(),
            account={
                "id": user.id,
                "email": user.email,
                "display_name": user.display_name,
                "birth_year": user.birth_year,
                "timezone": user.timezone,
                "created_at": user.created_at.isoformat(),
            },
            profile=profile.model_dump(mode="json"),
            life_stage_history=[i.model_dump(mode="json") for i in history.history],
            consents=[c.model_dump(mode="json") for c in consents.history],
            daily_logs=[log.model_dump(mode="json") for log in logs],
            periods=[p.model_dump(mode="json") for p in periods],
            reports=[r.model_dump(mode="json") for r in reports],
            subscription=subscription.model_dump(mode="json"),
        )

    async def delete_account(self, user: CurrentUser, *, confirm: bool) -> None:
        """Hard delete: cancela a assinatura, revoga sessões e apaga em cascata."""
        if not confirm:
            raise ValidationError(
                "Confirme que você quer apagar a conta.", code="confirmacao_ausente"
            )
        await self.billing.cancel_subscription_if_any(user.id)
        # O audit_log não tem FK para users, então a trilha sobrevive ao delete.
        await self.analytics.audit(user.id, "account_deleted", user.id)
        await self.auth.revoke_all_sessions(user.id)
        await self.auth.delete_user(user.id)
