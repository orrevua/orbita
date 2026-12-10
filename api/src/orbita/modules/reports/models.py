"""Registro de relatórios gerados. O conteúdo não é armazenado."""

from datetime import date

from sqlalchemy import Date, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from orbita.core.db import Base, TimestampMixin, new_uuid_str


class Report(Base, TimestampMixin):
    __tablename__ = "reports"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid_str)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    kind: Mapped[str] = mapped_column(String(8), nullable=False)  # basic | full
    period_start: Mapped[date] = mapped_column(Date, nullable=False)
    period_end: Mapped[date] = mapped_column(Date, nullable=False)
    access: Mapped[str] = mapped_column(String(16), nullable=False)  # free|subscription|one_off
    status: Mapped[str] = mapped_column(String(20), nullable=False)  # pending_payment|ready
