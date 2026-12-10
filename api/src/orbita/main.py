"""Aplicação FastAPI do Órbita."""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from orbita.core.config import settings
from orbita.core.errors import DomainError
from orbita.core.logging import access_log_middleware, configure_logging
from orbita.routes import api_router

API_PREFIX = "/api/v1"


def create_app() -> FastAPI:
    configure_logging()
    app = FastAPI(
        title="Órbita API",
        version="0.1.0",
        description="Saúde hormonal para todas as etapas da vida.",
        openapi_url=f"{API_PREFIX}/openapi.json",
        docs_url=f"{API_PREFIX}/docs",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.middleware("http")(access_log_middleware)

    @app.exception_handler(DomainError)
    async def domain_error_handler(_: Request, exc: DomainError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": {"code": exc.code, "message": exc.message}},
        )

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(_: Request, __: RequestValidationError) -> JSONResponse:
        # Mesmo formato de erro do domínio; o detalhe fica no log do cliente.
        return JSONResponse(
            status_code=422,
            content={"error": {"code": "dados_invalidos", "message": "Confira os dados enviados."}},
        )

    @app.get("/health", operation_id="health", tags=["health"])
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    app.include_router(api_router, prefix=API_PREFIX)
    return app


app = create_app()
