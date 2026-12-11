"""Configuração da aplicação. Nenhum outro módulo lê variáveis de ambiente."""

from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=(".env", "../.env"), extra="ignore")

    env: Literal["local", "test", "staging", "production"] = Field(
        default="local", alias="ORBITA_ENV"
    )
    database_url: str = Field(
        default="postgresql+asyncpg://orbita:orbita@localhost:5432/orbita",
        alias="DATABASE_URL",
    )
    test_database_url: str = Field(
        default="postgresql+asyncpg://orbita:orbita@localhost:5432/orbita_test",
        alias="TEST_DATABASE_URL",
    )

    # Chave AES-GCM de 32 bytes em base64, usada em notas e condições.
    field_encryption_key: str = Field(
        default="dGVzdC1rZXktbm90LWZvci1wcm9kdWN0aW9uLTMyYnl0ZQ==",
        alias="FIELD_ENCRYPTION_KEY",
    )
    research_salt: str = Field(default="dev-salt", alias="RESEARCH_SALT")

    session_cookie_name: str = Field(default="orbita_session", alias="SESSION_COOKIE_NAME")
    # `lax` exige front e API no mesmo site (ex.: app. e api. do mesmo domínio).
    # Em domínios diferentes o navegador não manda o cookie: aí é `none`, que
    # obriga Secure e deixa a proteção de CSRF por conta do X-Requested-With.
    session_cookie_samesite: Literal["lax", "none"] = Field(
        default="lax", alias="SESSION_COOKIE_SAMESITE"
    )
    session_ttl_days: int = Field(default=30, alias="SESSION_TTL_DAYS")
    cors_origins: str = Field(default="http://localhost:5173", alias="CORS_ORIGINS")
    terms_version: str = Field(default="2026-01-v1", alias="TERMS_VERSION")

    payment_provider: Literal["fake", "mercadopago"] = Field(
        default="fake", alias="PAYMENT_PROVIDER"
    )
    # Token de produção do Mercado Pago. Vazio enquanto o provider for `fake`.
    mercadopago_access_token: str = Field(default="", alias="MERCADOPAGO_ACCESS_TOKEN")
    # URL pública desta API: o gateway precisa dela para chamar o webhook.
    public_api_url: str = Field(default="http://localhost:8000", alias="PUBLIC_API_URL")
    payment_webhook_secret: str = Field(
        default="dev-webhook-secret", alias="PAYMENT_WEBHOOK_SECRET"
    )
    plus_monthly_price_cents: int = Field(default=1500, alias="PLUS_MONTHLY_PRICE_CENTS")
    full_report_price_cents: int = Field(default=1900, alias="FULL_REPORT_PRICE_CENTS")
    checkout_return_url: str = Field(
        default="http://localhost:5173/plano", alias="CHECKOUT_RETURN_URL"
    )

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def cookie_secure(self) -> bool:
        return self.env in ("staging", "production")


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
