"""Criptografia de campo: ida e volta, e o que acontece se a chave mudar."""

import base64

import pytest

from orbita.core.config import settings
from orbita.core.crypto import decrypt, encrypt
from orbita.core.errors import ServiceUnavailable


def test_round_trip() -> None:
    assert decrypt(encrypt("endometriose")) == "endometriose"


def test_decrypt_with_another_key_has_a_readable_cause(monkeypatch: pytest.MonkeyPatch) -> None:
    """Trocar a chave não pode virar um 500 com stack trace de InvalidTag."""
    token = encrypt("endometriose")
    monkeypatch.setattr(
        settings, "field_encryption_key", base64.b64encode(b"x" * 32).decode("ascii")
    )

    with pytest.raises(ServiceUnavailable) as error:
        decrypt(token)

    assert error.value.code == "dado_ilegivel"
