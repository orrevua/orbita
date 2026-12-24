"""Registro dos routers de todos os módulos."""

from fastapi import APIRouter

from orbita.modules.admin.router import router as admin_router
from orbita.modules.auth.router import router as auth_router
from orbita.modules.billing import dev_router
from orbita.modules.billing.router import router as billing_router
from orbita.modules.consent.router import router as consent_router
from orbita.modules.cycles.router import router as cycles_router
from orbita.modules.insights.router import router as insights_router
from orbita.modules.privacy.router import router as privacy_router
from orbita.modules.profile.router import router as profile_router
from orbita.modules.reports.router import router as reports_router
from orbita.modules.tracking.router import router as tracking_router

api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(consent_router)
api_router.include_router(profile_router)
api_router.include_router(tracking_router)
api_router.include_router(cycles_router)
api_router.include_router(insights_router)
api_router.include_router(billing_router)
api_router.include_router(reports_router)
api_router.include_router(privacy_router)
api_router.include_router(admin_router)

if dev_router.is_enabled():
    # Atalho de checkout do ambiente de desenvolvimento; fora dele não existe rota.
    api_router.include_router(dev_router.router)
