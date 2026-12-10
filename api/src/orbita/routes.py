"""Registro dos routers de todos os módulos."""

from fastapi import APIRouter

from orbita.modules.auth.router import router as auth_router
from orbita.modules.consent.router import router as consent_router
from orbita.modules.profile.router import router as profile_router

api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(consent_router)
api_router.include_router(profile_router)
