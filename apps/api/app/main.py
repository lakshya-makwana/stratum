import logging

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from starlette.middleware.base import RequestResponseEndpoint

from app.api.v1 import analysis, auth, demo, planning, reports, scenarios, workspaces
from app.api.v1.deps import SessionDep
from app.core.config import get_settings
from app.core.errors import error_response, install_error_handlers
from app.core.logging import configure_logging
from app.core.rate_limit import AuthLimiter
from app.schemas.auth import HealthResponse
from app.schemas.errors import ErrorEnvelope


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging()
    app = FastAPI(
        title="Stratum API",
        version="0.1.0",
        responses={code: {"model": ErrorEnvelope} for code in (401, 403, 404, 409, 422, 429, 503)},
    )
    app.state.settings = settings
    limiter = AuthLimiter(settings.auth_attempts_per_minute)
    uploads = AuthLimiter(30)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.web_origin],
        allow_credentials=True,
        allow_methods=["GET", "POST", "DELETE"],
        allow_headers=["Content-Type"],
    )
    install_error_handlers(app)
    app.include_router(demo.router, prefix="/api/v1")
    app.include_router(reports.router, prefix="/api/v1")
    app.include_router(auth.router, prefix="/api/v1")
    app.include_router(analysis.router, prefix="/api/v1")
    app.include_router(planning.router, prefix="/api/v1")
    app.include_router(scenarios.router, prefix="/api/v1")
    app.include_router(workspaces.router, prefix="/api/v1")

    @app.middleware("http")
    async def request_policy(request: Request, call_next: RequestResponseEndpoint) -> Response:
        if request.method == "POST" and request.url.path.startswith("/api/v1/auth/"):
            key = request.client.host if request.client else "unknown"
            if not limiter.allows(key):
                return error_response(
                    429, "rate_limited", "Too many attempts. Try again in a minute."
                )
        if (
            request.method == "POST"
            and request.url.path
            in {
                "/api/v1/datasets",
                "/api/v1/datasets/preview",
                "/api/v1/datasets/synthetic",
            }
            and not uploads.allows(request.client.host if request.client else "unknown")
        ):
            return error_response(429, "rate_limited", "Try again in a minute.")
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        logging.getLogger("stratum").info(
            "%s %s %s", request.method, request.url.path, response.status_code
        )
        return response

    @app.get("/api/v1/health", response_model=HealthResponse)
    def health(session: SessionDep) -> HealthResponse:
        session.execute(text("SELECT 1"))
        return HealthResponse(status="ok")

    return app
