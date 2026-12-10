from pydantic import BaseModel


class RetentionOut(BaseModel):
    window_days: int
    cohort_size: int
    percent_active: float | None


class MetricsOut(BaseModel):
    """Seção 1.5 da arquitetura. Tudo agregado, com grupos pequenos suprimidos."""

    generated_at: str
    users_total: int
    retention: list[RetentionOut]
    stage_changers_total: int
    stage_changers_still_active_percent: float | None
    without_fertility_total: int
    without_fertility_active_percent: float | None
    reports_by_kind: dict[str, int]
    reports_by_access: dict[str, int]
    subscription_conversion_percent: float | None
    one_off_conversion_percent: float | None
    by_life_stage: dict[str, int]
    by_contraception: dict[str, int]
