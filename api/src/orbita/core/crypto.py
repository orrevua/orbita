"""Criptografia de campo (AES-GCM) para texto livre e condições de saúde.

O disco já é criptografado pelo provedor; isto protege contra leitura direta
do banco (dump, backup, acesso administrativo).
"""

import base64
import hashlib
import hmac
import logging
import os
import secrets

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from orbita.core.config import settings
from orbita.core.errors import ServiceUnavailable

logger = logging.getLogger(__name__)

_NONCE_BYTES = 12


def _key() -> bytes:
    raw = base64.b64decode(settings.field_encryption_key)
    if len(raw) != 32:
        raw = hashlib.sha256(raw).digest()
    return raw


def encrypt(plaintext: str) -> str:
    """Devolve base64(nonce || ciphertext)."""
    nonce = os.urandom(_NONCE_BYTES)
    data = AESGCM(_key()).encrypt(nonce, plaintext.encode("utf-8"), None)
    return base64.b64encode(nonce + data).decode("ascii")


def decrypt(token: str) -> str:
    raw = base64.b64decode(token)
    nonce, data = raw[:_NONCE_BYTES], raw[_NONCE_BYTES:]
    try:
        return AESGCM(_key()).decrypt(nonce, data, None).decode("utf-8")
    except InvalidTag as error:
        # Trocar a FIELD_ENCRYPTION_KEY torna ilegível o que já estava gravado.
        # Devolver vazio esconderia perda de dado, então a resposta falha — mas
        # com uma causa legível, em vez de um stack trace de InvalidTag.
        logger.error("campo não decifrado: a FIELD_ENCRYPTION_KEY não é a que gravou o dado")
        raise ServiceUnavailable(
            "Não foi possível ler um dado criptografado da sua conta.",
            code="dado_ilegivel",
        ) from error


def encrypt_optional(plaintext: str | None) -> str | None:
    return encrypt(plaintext) if plaintext else None


def decrypt_optional(token: str | None) -> str | None:
    return decrypt(token) if token else None


def new_token(nbytes: int = 32) -> str:
    """Token de sessão opaco. Só o hash vai para o banco."""
    return secrets.token_urlsafe(nbytes)


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def pseudonymous_id(user_id: str) -> str:
    """ID pseudônimo do export de pesquisa: HMAC(user_id, RESEARCH_SALT)."""
    return hmac.new(
        settings.research_salt.encode("utf-8"), user_id.encode("utf-8"), hashlib.sha256
    ).hexdigest()
