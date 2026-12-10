"""Perfil: etapa da vida, contracepção, condições e módulos ativos."""

from datetime import date

from sqlalchemy import Date, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from orbita.core.db import Base, TimestampMixin, new_uuid_str


class Profile(Base, TimestampMixin):
    __tablename__ = "profiles"

    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    life_stage: Mapped[str | None] = mapped_column(String(32), default=None)
    contraception: Mapped[str] = mapped_column(String(32), default="none", nullable=False)
    # Condições de saúde são dado sensível: ficam criptografadas (JSON de slugs).
    conditions_encrypted: Mapped[str | None] = mapped_column(Text, default=None)
    fertility_enabled: Mapped[bool] = mapped_column(default=False, nullable=False)
    pregnancy_enabled: Mapped[bool] = mapped_column(default=False, nullable=False)
    # `other`: a pessoa escolhe se quer previsões de ciclo.
    predictions_enabled: Mapped[bool] = mapped_column(default=False, nullable=False)


class LifeStageHistory(Base, TimestampMixin):
    """Histórico de etapas. É a métrica principal do produto: nunca apagar."""

    __tablename__ = "life_stage_history"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid_str)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    life_stage: Mapped[str] = mapped_column(String(32), nullable=False)
    started_at: Mapped[date] = mapped_column(Date, nullable=False)
    ended_at: Mapped[date | None] = mapped_column(Date, default=None)
