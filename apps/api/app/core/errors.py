from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError
from sqlalchemy.exc import TimeoutError as PoolTimeout
from starlette.exceptions import HTTPException


class DomainError(Exception):
    def __init__(self, status: int, code: str, message: str) -> None:
        self.status = status
        self.code = code
        self.message = message


def error_response(status: int, code: str, message: str) -> JSONResponse:
    return JSONResponse(
        status_code=status, content={"error": {"code": code, "message": message, "detail": {}}}
    )


def install_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(PoolTimeout)
    @app.exception_handler(OperationalError)
    async def database_error(request: Request, exc: OperationalError | PoolTimeout) -> JSONResponse:
        return error_response(503, "service_unavailable", "Database unavailable. Please try again.")

    @app.exception_handler(DomainError)
    async def domain_error(request: Request, exc: DomainError) -> JSONResponse:
        return error_response(exc.status, exc.code, exc.message)

    @app.exception_handler(RequestValidationError)
    async def validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
        return error_response(422, "validation_failed", "Check the submitted fields and try again.")

    @app.exception_handler(HTTPException)
    async def http_error(request: Request, exc: HTTPException) -> JSONResponse:
        return error_response(
            exc.status_code,
            "request_too_large"
            if exc.status_code == status.HTTP_413_CONTENT_TOO_LARGE
            else "http_error",
            str(exc.detail),
        )
