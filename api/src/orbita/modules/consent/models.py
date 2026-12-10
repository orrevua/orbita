"""Consentimento LGPD: tabela append-only."""

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from orbita.core.db import Base, TimestampMixin, new_uuid_str


class Consent(Base, TimestampMixin):
    """Append-only: revogar é inserir uma linha nova com `granted=False`."""

    __tablename__ = "consents"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid_str)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    purpose: Mapped[str] = mapped_column(String(32), nullable=False)  # personal_use | research
    granted: Mapped[bool] = mapped_column(nullable=False)
    terms_version: Mapped[str] = mapped_column(String(32), nullable=False)
