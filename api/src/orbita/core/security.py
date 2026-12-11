"""Senha (argon2id) e utilidades de cookie de sessão."""

from argon2 import PasswordHasher
from argon2.exceptions import VerificationError, VerifyMismatchError
from fastapi import Response

from orbita.core.config import settings

_hasher = PasswordHasher()


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_password(password_hash: str, password: str) -> bool:
    try:
        return _hasher.verify(password_hash, password)
    except (VerifyMismatchError, VerificationError):
        return False


def needs_rehash(password_hash: str) -> bool:
    return _hasher.check_needs_rehash(password_hash)


def _cookie_secure() -> bool:
    """`SameSite=None` sem `Secure` é descartado por todo navegador atual."""
    return settings.cookie_secure or settings.session_cookie_samesite == "none"


def set_session_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key=settings.session_cookie_name,
        value=token,
        httponly=True,
        secure=_cookie_secure(),
        samesite=settings.session_cookie_samesite,
        max_age=settings.session_ttl_days * 24 * 3600,
        path="/",
    )


def clear_session_cookie(response: Response) -> None:
    # Os atributos precisam bater com os do set, senão o navegador não apaga.
    response.delete_cookie(
        key=settings.session_cookie_name,
        path="/",
        httponly=True,
        secure=_cookie_secure(),
        samesite=settings.session_cookie_samesite,
    )
