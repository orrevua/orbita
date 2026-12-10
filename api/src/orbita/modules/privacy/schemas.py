from typing import Any

from pydantic import BaseModel


class ExportOut(BaseModel):
    """Export completo da conta, em JSON. Tudo que o app guarda sobre você."""

    generated_at: str
    account: dict[str, Any]
    profile: dict[str, Any] | None
    life_stage_history: list[dict[str, Any]]
    consents: list[dict[str, Any]]
    daily_logs: list[dict[str, Any]]
    periods: list[dict[str, Any]]
    reports: list[dict[str, Any]]
    subscription: dict[str, Any] | None
