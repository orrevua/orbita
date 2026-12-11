"""Cadastro, login, sessão e isolamento entre usuárias."""

import pytest
from httpx import AsyncClient

from orbita.core.config import settings


async def test_sign_up_creates_session_and_returns_me(client: AsyncClient) -> None:
    response = await client.post(
        "/auth/sign-up",
        json={"email": "nova@exemplo.com", "password": "senha-forte-123", "display_name": "Sam"},
    )
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "nova@exemplo.com"
    assert body["display_name"] == "Sam"
    assert body["onboarding_complete"] is False
    assert body["consent_required"] is True
    assert settings.session_cookie_name in response.cookies


async def test_sign_up_rejects_duplicate_email(client: AsyncClient) -> None:
    payload = {"email": "dup@exemplo.com", "password": "senha-forte-123", "display_name": "Dup"}
    await client.post("/auth/sign-up", json=payload)
    response = await client.post("/auth/sign-up", json=payload)
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "email_em_uso"


async def test_log_in_and_log_out(client: AsyncClient) -> None:
    await client.post(
        "/auth/sign-up",
        json={"email": "lo@exemplo.com", "password": "senha-forte-123", "display_name": "Lo"},
    )
    await client.post("/auth/log-out")
    assert (await client.get("/me")).status_code == 401

    response = await client.post(
        "/auth/log-in", json={"email": "lo@exemplo.com", "password": "senha-forte-123"}
    )
    assert response.status_code == 200
    assert (await client.get("/me")).status_code == 200


async def test_log_in_with_wrong_password_fails(client: AsyncClient) -> None:
    await client.post(
        "/auth/sign-up",
        json={"email": "wp@exemplo.com", "password": "senha-forte-123", "display_name": "Wp"},
    )
    response = await client.post(
        "/auth/log-in", json={"email": "wp@exemplo.com", "password": "senha-errada-123"}
    )
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "credenciais_invalidas"


async def test_me_requires_session(client: AsyncClient) -> None:
    assert (await client.get("/me")).status_code == 401


async def test_mutation_without_csrf_header_is_blocked(client: AsyncClient) -> None:
    response = await client.post(
        "/auth/sign-up",
        json={"email": "csrf@exemplo.com", "password": "senha-forte-123", "display_name": "C"},
        headers={"X-Requested-With": ""},
    )
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "csrf_ausente"


async def test_password_is_never_returned(client: AsyncClient) -> None:
    response = await client.post(
        "/auth/sign-up",
        json={"email": "pw@exemplo.com", "password": "senha-forte-123", "display_name": "Pw"},
    )
    assert "senha-forte-123" not in response.text
    assert "password" not in response.json()


async def test_session_cookie_is_locked_down(client: AsyncClient) -> None:
    response = await client.post(
        "/auth/sign-up",
        json={"email": "cookie@exemplo.com", "password": "senha-forte-123", "display_name": "Alex"},
    )

    cookie = response.headers["set-cookie"].lower()
    assert "httponly" in cookie
    assert "samesite=lax" in cookie


async def test_cross_site_cookie_is_always_secure(
    client: AsyncClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`SameSite=None` sem `Secure` o navegador descarta: nunca pode sair assim."""
    monkeypatch.setattr(settings, "session_cookie_samesite", "none")

    response = await client.post(
        "/auth/sign-up",
        json={"email": "none@exemplo.com", "password": "senha-forte-123", "display_name": "Alex"},
    )

    cookie = response.headers["set-cookie"].lower()
    assert "samesite=none" in cookie
    assert "secure" in cookie
