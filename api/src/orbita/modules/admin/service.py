"""Painel admin: métricas agregadas e export de pesquisa. Todo acesso é auditado."""

import csv
import io
from datetime import UTC, datetime

from sqlalchemy.ext.asyncio import AsyncSession

from orbita.core.crypto import pseudonymous_id
from orbita.modules.admin import domain
from orbita.modules.admin.repository import AdminRepository
from orbita.modules.admin.schemas import MetricsOut, RetentionOut
from orbita.modules.analytics.service import AnalyticsService

RESEARCH_COLUMNS = (
    "id_pseudonimo",
    "faixa_etaria",
    "etapa",
    "contracepcao",
    "fertilidade_ativa",
    "cadastro_em",
    "dias_registrados",
)
# TODO(open-question): incluir condições (endometriose, SOP) depende do texto do
# termo de consentimento de pesquisa. Enquanto não decidido, ficam de fora.


class AdminService:
    def __init__(self, db: AsyncSession) -> None:
        self.repo = AdminRepository(db)
        self.analytics = AnalyticsService(db)

    async def metrics(self, actor_id: str) -> MetricsOut:
        await self.analytics.audit(actor_id, "admin_metrics_viewed")
        users_total = await self.repo.users_total()
        retention = [
            RetentionOut(
                window_days=days,
                cohort_size=(cohort := await self.repo.cohort_size(days)),
                percent_active=domain.percentage(
                    await self.repo.cohort_active(days, domain.ACTIVE_WINDOW_DAYS), cohort
                ),
            )
            for days in domain.RETENTION_WINDOWS_DAYS
        ]
        changers = await self.repo.stage_changers()
        no_fertility = await self.repo.without_fertility()
        return MetricsOut(
            generated_at=datetime.now(UTC).isoformat(),
            users_total=users_total,
            retention=retention,
            stage_changers_total=changers,
            stage_changers_still_active_percent=domain.percentage(
                await self.repo.stage_changers_active(domain.ACTIVE_WINDOW_DAYS), changers
            ),
            without_fertility_total=no_fertility,
            without_fertility_active_percent=domain.percentage(
                await self.repo.without_fertility_active(domain.ACTIVE_WINDOW_DAYS), no_fertility
            ),
            reports_by_kind=await self.repo.reports_by_kind(),
            reports_by_access=await self.repo.reports_by_access(),
            subscription_conversion_percent=domain.percentage(
                await self.repo.subscribers(), users_total
            ),
            one_off_conversion_percent=domain.percentage(
                await self.repo.one_off_buyers(), users_total
            ),
            by_life_stage=domain.suppress_small(await self.repo.by_life_stage()),
            by_contraception=domain.suppress_small(await self.repo.by_contraception()),
        )

    async def research_csv(self, actor_id: str) -> str:
        await self.analytics.audit(actor_id, "research_export")
        today = datetime.now(UTC).date()
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        writer.writerow(RESEARCH_COLUMNS)
        for (
            user_id,
            birth_year,
            life_stage,
            contraception,
            fertility,
            created,
            logs,
        ) in await self.repo.research_rows():
            writer.writerow(
                [
                    pseudonymous_id(user_id),
                    domain.age_band(birth_year, today),
                    life_stage or "nao_informado",
                    contraception or "nao_informado",
                    "sim" if fertility else "nao",
                    created.strftime("%Y-%m"),
                    logs,
                ]
            )
        return buffer.getvalue()
