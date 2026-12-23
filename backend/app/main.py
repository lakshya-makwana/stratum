import logging
from time import monotonic
from uuid import uuid4

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from starlette.middleware.base import RequestResponseEndpoint

from app.api.v1 import analysis, auth, demo, planning, reports, scenarios, workspaces
from app.api.v1.deps import SessionDep
from app.core.body_limit import BodyLimit
from app.core.config import get_settings
from app.core.errors import error_response, install_error_handlers
from app.core.logging import configure_logging
from app.core.rate_limit import AuthLimiter
from app.schemas.auth import HealthResponse
from app.schemas.errors import ErrorEnvelope


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging()
    production = settings.app_env == "production"
    app = FastAPI(
        openapi_url=None if production else "/openapi.json",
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
    app.add_middleware(BodyLimit)
    install_error_handlers(app)
    app.include_router(demo.router, prefix="/api/v1")
    app.include_router(reports.router, prefix="/api/v1")
    app.include_router(auth.router, prefix="/api/v1")
    app.include_router(analysis.router, prefix="/api/v1")
    app.include_router(planning.router, prefix="/api/v1")
    app.include_router(scenarios.router, prefix="/api/v1")
    app.include_router(workspaces.router, prefix="/api/v1")

    demo_limit = AuthLimiter(90)

    def limit_for(path: str, method: str) -> AuthLimiter | None:
        if path.startswith("/api/v1/demo/"):
            return demo_limit
        if method == "POST":
            if path.startswith("/api/v1/auth/"):
                return limiter
            if path in {
                "/api/v1/datasets",
                "/api/v1/datasets/preview",
                "/api/v1/datasets/synthetic",
            }:
                return uploads
        return None

    @app.middleware("http")
    async def request_policy(request: Request, call_next: RequestResponseEndpoint) -> Response:
        started = monotonic()
        key = request.client.host if request.client else "unknown"
        path = request.url.path.rstrip("/")
        limit = limit_for(path, request.method)
        response: Response
        if limit and not limit.allows(key):
            response = error_response(
                429, "rate_limited", "Too many requests. Try again in a minute."
            )
            response.headers["Retry-After"] = "60"
        else:
            response = await call_next(request)
        response.headers["X-Request-ID"] = uuid4().hex
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        logging.getLogger("stratum").info(
            "%s %s %s %s %.1fms",
            response.headers["X-Request-ID"],
            request.method,
            getattr(request.scope.get("route"), "path", "unmatched"),
            response.status_code,
            1000 * (monotonic() - started),
        )
        return response

    @app.get("/live", include_in_schema=False)
    def live() -> HealthResponse:
        return HealthResponse(status="ok")

    @app.get("/api/v1/health", response_model=HealthResponse)
    def health(session: SessionDep) -> HealthResponse:
        session.execute(text("SELECT 1"))
        return HealthResponse(status="ok")

    return app
