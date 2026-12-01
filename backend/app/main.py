"""The FastAPI application factory."""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.errors import ApiError, ErrorCode
from app.core.logging import configure_logging


def create_app() -> FastAPI:
    """Build the application."""
    configure_logging(settings.log_level)
    app = FastAPI(title="Sheet Music Studio API", version="0.1.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=False,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        allow_headers=["Content-Type"],
    )
    _register_handlers(app)
    _register_health(app)
    app.include_router(api_router, prefix="/api/v1")
    return app


def _register_health(app: FastAPI) -> None:
    """Register the health probe; it is not versioned (DEV-API-03)."""

    @app.get("/healthz")
    def healthz() -> dict[str, str]:
        return {"status": "ok"}


def _register_handlers(app: FastAPI) -> None:
    """Render typed errors as `{detail, code}` (DEV-API-10)."""

    @app.exception_handler(ApiError)
    async def handle_api_error(_request: Request, exc: ApiError) -> JSONResponse:
        content = {"detail": exc.detail, "code": exc.code}
        return JSONResponse(status_code=exc.status_code, content=content)

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        _request: Request, _exc: RequestValidationError
    ) -> JSONResponse:
        content = {"detail": "The request is not valid", "code": ErrorCode.VALIDATION_ERROR}
        return JSONResponse(status_code=422, content=content)


app = create_app()
