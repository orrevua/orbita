"""Contrato HTTP do módulo auth."""

from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class SignUpIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    display_name: str = Field(min_length=1, max_length=80, description="Como prefere ser chamada")
    birth_year: int | None = Field(default=None, ge=1900, le=2100)


class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class MeOut(BaseModel):
    id: str
    email: EmailStr
    display_name: str
    role: str
    birth_year: int | None
    timezone: str
    created_at: datetime
    onboarding_complete: bool
    consent_required: bool


class SessionOut(BaseModel):
    ok: bool = True
