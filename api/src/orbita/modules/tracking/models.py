"""Tabelas de registro: períodos, registros diários e catálogos."""

from datetime import date

from sqlalchemy import ARRAY, Date, ForeignKey, Integer, Numeric, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from orbita.core.db import Base, TimestampMixin, new_uuid_str


class Period(Base, TimestampMixin):
    """Uma menstruação. `end_date` nulo = período em aberto."""

    __tablename__ = "periods"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid_str)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date | None] = mapped_column(Date, default=None)


class DailyLog(Base, TimestampMixin):
    """Um registro por dia. O id é UUID v7 e pode vir do cliente (offline-first)."""

    __tablename__ = "daily_logs"
    __table_args__ = (UniqueConstraint("user_id", "date", name="user_date"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid_str)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    date: Mapped[date] = mapped_column(Date, nullable=False)
    bleeding: Mapped[str | None] = mapped_column(String(16), default=None)
    pain_level: Mapped[int | None] = mapped_column(Integer, default=None)
    mood: Mapped[str | None] = mapped_column(String(24), default=None)
    energy: Mapped[int | None] = mapped_column(Integer, default=None)
    libido: Mapped[int | None] = mapped_column(Integer, default=None)
    sleep_hours: Mapped[float | None] = mapped_column(Numeric(4, 1), default=None)
    sleep_quality: Mapped[int | None] = mapped_column(Integer, default=None)
    # Texto livre é dado sensível: só entra criptografado.
    notes_encrypted: Mapped[str | None] = mapped_column(Text, default=None)


class Symptom(Base, TimestampMixin):
    """Catálogo de sintomas (seed). Novo sintoma não exige migração."""

    __tablename__ = "symptoms"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid_str)
    slug: Mapped[str] = mapped_column(String(48), unique=True, nullable=False)
    label_pt: Mapped[str] = mapped_column(String(80), nullable=False)
    category: Mapped[str] = mapped_column(String(32), nullable=False)
    life_stages: Mapped[list[str]] = mapped_column(ARRAY(String(32)), nullable=False)
    active: Mapped[bool] = mapped_column(default=True, nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)


class PainLocation(Base, TimestampMixin):
    """Catálogo de locais de dor (seed)."""

    __tablename__ = "pain_locations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid_str)
    slug: Mapped[str] = mapped_column(String(48), unique=True, nullable=False)
    label_pt: Mapped[str] = mapped_column(String(80), nullable=False)
    active: Mapped[bool] = mapped_column(default=True, nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)


class DailyLogSymptom(Base, TimestampMixin):
    __tablename__ = "daily_log_symptoms"
    __table_args__ = (UniqueConstraint("daily_log_id", "symptom_id", name="log_symptom"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid_str)
    daily_log_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("daily_logs.id", ondelete="CASCADE"), index=True, nullable=False
    )
    symptom_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("symptoms.id", ondelete="CASCADE"), nullable=False
    )
    intensity: Mapped[int] = mapped_column(Integer, default=1, nullable=False)


class DailyLogPainLocation(Base, TimestampMixin):
    __tablename__ = "daily_log_pain_locations"
    __table_args__ = (UniqueConstraint("daily_log_id", "pain_location_id", name="log_pain"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid_str)
    daily_log_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("daily_logs.id", ondelete="CASCADE"), index=True, nullable=False
    )
    pain_location_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("pain_locations.id", ondelete="CASCADE"), nullable=False
    )


class DailyLogMedication(Base, TimestampMixin):
    """Medicação ou remédio tomado. Texto curto, sem catálogo no MVP."""

    __tablename__ = "daily_log_medications"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid_str)
    daily_log_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("daily_logs.id", ondelete="CASCADE"), index=True, nullable=False
    )
    name: Mapped[str] = mapped_column(String(80), nullable=False)
    note: Mapped[str | None] = mapped_column(String(160), default=None)
