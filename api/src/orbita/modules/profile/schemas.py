from datetime import date

from pydantic import BaseModel, Field

from orbita.modules.profile.domain import Contraception, LifeStage


class ProfileOut(BaseModel):
    life_stage: LifeStage | None
    contraception: Contraception
    conditions: list[str]
    fertility_enabled: bool
    pregnancy_enabled: bool
    predictions_enabled: bool
    onboarding_complete: bool


class ProfileIn(BaseModel):
    """Atualização parcial: só os campos enviados mudam."""

    life_stage: LifeStage | None = None
    contraception: Contraception | None = None
    conditions: list[str] | None = Field(default=None, max_length=20)
    fertility_enabled: bool | None = None
    predictions_enabled: bool | None = None


class LifeStageIn(BaseModel):
    life_stage: LifeStage


class LifeStageChangeOut(BaseModel):
    life_stage: LifeStage
    suggest_disable_fertility: bool
    fertility_enabled: bool


class LifeStageHistoryItem(BaseModel):
    life_stage: LifeStage
    started_at: date
    ended_at: date | None


class LifeStageHistoryOut(BaseModel):
    current: LifeStage | None
    history: list[LifeStageHistoryItem]
