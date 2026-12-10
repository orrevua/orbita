"""Leituras agregadas do painel.

Usa SQL textual de propósito: o admin cruza tabelas de vários módulos e não pode
importar o ORM de nenhum deles (regra de import do AGENTS.md).
"""

from datetime import date
from typing import Any

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


class AdminRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def _scalar(self, sql: str, **params: Any) -> int:
        result = await self.db.execute(text(sql), params)
        return int(result.scalar_one())

    async def _counts(self, sql: str, **params: Any) -> dict[str, int]:
        result = await self.db.execute(text(sql), params)
        return {str(key): int(count) for key, count in result.all()}

    async def users_total(self) -> int:
        return await self._scalar("SELECT count(*) FROM users WHERE role = 'user'")

    async def cohort_size(self, days: int) -> int:
        return await self._scalar(
            "SELECT count(*) FROM users WHERE role = 'user'"
            " AND created_at <= now() - make_interval(days => :days)",
            days=days,
        )

    async def cohort_active(self, days: int, active_days: int) -> int:
        return await self._scalar(
            "SELECT count(*) FROM users WHERE role = 'user'"
            " AND created_at <= now() - make_interval(days => :days)"
            " AND last_active_at >= now() - make_interval(days => :active_days)",
            days=days,
            active_days=active_days,
        )

    async def stage_changers(self) -> int:
        return await self._scalar(
            "SELECT count(*) FROM ("
            " SELECT user_id FROM life_stage_history GROUP BY user_id HAVING count(*) > 1) t"
        )

    async def stage_changers_active(self, active_days: int) -> int:
        return await self._scalar(
            "SELECT count(*) FROM users u WHERE u.role = 'user'"
            " AND u.last_active_at >= now() - make_interval(days => :active_days)"
            " AND (SELECT count(*) FROM life_stage_history h WHERE h.user_id = u.id) > 1",
            active_days=active_days,
        )

    async def without_fertility(self) -> int:
        return await self._scalar("SELECT count(*) FROM profiles WHERE fertility_enabled = false")

    async def without_fertility_active(self, active_days: int) -> int:
        return await self._scalar(
            "SELECT count(*) FROM profiles p JOIN users u ON u.id = p.user_id"
            " WHERE p.fertility_enabled = false"
            " AND u.last_active_at >= now() - make_interval(days => :active_days)",
            active_days=active_days,
        )

    async def reports_by_kind(self) -> dict[str, int]:
        return await self._counts("SELECT kind, count(*) FROM reports GROUP BY kind")

    async def reports_by_access(self) -> dict[str, int]:
        return await self._counts("SELECT access, count(*) FROM reports GROUP BY access")

    async def subscribers(self) -> int:
        return await self._scalar(
            "SELECT count(DISTINCT user_id) FROM subscriptions WHERE status = 'active'"
        )

    async def one_off_buyers(self) -> int:
        return await self._scalar(
            "SELECT count(DISTINCT user_id) FROM reports WHERE access = 'one_off'"
        )

    async def by_life_stage(self) -> dict[str, int]:
        return await self._counts(
            "SELECT coalesce(life_stage, 'nao_informado'), count(*) FROM profiles GROUP BY 1"
        )

    async def by_contraception(self) -> dict[str, int]:
        return await self._counts(
            "SELECT contraception, count(*) FROM profiles GROUP BY contraception"
        )

    async def research_rows(self) -> list[tuple[str, int | None, str | None, str, bool, date, int]]:
        """Só quem tem consentimento `research` vigente. Sem e-mail, nome ou notas."""
        result = await self.db.execute(
            text(
                """
                WITH current_consent AS (
                    SELECT DISTINCT ON (user_id) user_id, granted
                    FROM consents WHERE purpose = 'research'
                    ORDER BY user_id, created_at DESC
                )
                SELECT u.id, u.birth_year, p.life_stage, p.contraception,
                       p.fertility_enabled, u.created_at::date,
                       (SELECT count(*) FROM daily_logs d WHERE d.user_id = u.id)
                FROM users u
                JOIN current_consent c ON c.user_id = u.id AND c.granted
                LEFT JOIN profiles p ON p.user_id = u.id
                WHERE u.role = 'user'
                ORDER BY u.created_at
                """
            )
        )
        return [tuple(row) for row in result.all()]
