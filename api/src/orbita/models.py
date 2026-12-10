"""Importa todas as tabelas para o Alembic enxergar o metadata completo."""

from orbita.core.db import Base
from orbita.modules.analytics.models import AuditLog, ProductEvent
from orbita.modules.auth.models import Session, User
from orbita.modules.consent.models import Consent
from orbita.modules.profile.models import LifeStageHistory, Profile

__all__ = [
    "AuditLog",
    "Base",
    "Consent",
    "LifeStageHistory",
    "ProductEvent",
    "Profile",
    "Session",
    "User",
]
