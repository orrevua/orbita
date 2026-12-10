"""Importa todas as tabelas para o Alembic enxergar o metadata completo."""

from orbita.core.db import Base
from orbita.modules.analytics.models import AuditLog, ProductEvent
from orbita.modules.auth.models import Session, User
from orbita.modules.billing.models import Payment, Plan, Subscription
from orbita.modules.consent.models import Consent
from orbita.modules.profile.models import LifeStageHistory, Profile
from orbita.modules.reports.models import Report
from orbita.modules.tracking.models import (
    DailyLog,
    DailyLogMedication,
    DailyLogPainLocation,
    DailyLogSymptom,
    PainLocation,
    Period,
    Symptom,
)

__all__ = [
    "AuditLog",
    "Base",
    "Consent",
    "DailyLog",
    "DailyLogMedication",
    "DailyLogPainLocation",
    "DailyLogSymptom",
    "LifeStageHistory",
    "PainLocation",
    "Payment",
    "Period",
    "Plan",
    "ProductEvent",
    "Profile",
    "Report",
    "Session",
    "Subscription",
    "Symptom",
    "User",
]
