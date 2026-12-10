from datetime import datetime
from typing import Literal

from pydantic import BaseModel

ConsentPurpose = Literal["personal_use", "research"]


class ConsentIn(BaseModel):
    purpose: ConsentPurpose
    granted: bool


class ConsentsIn(BaseModel):
    """Onboarding envia as duas finalidades de uma vez."""

    personal_use: bool
    research: bool


class ConsentOut(BaseModel):
    purpose: ConsentPurpose
    granted: bool
    terms_version: str
    created_at: datetime


class ConsentStateOut(BaseModel):
    personal_use: bool
    research: bool
    terms_version: str
    history: list[ConsentOut]
