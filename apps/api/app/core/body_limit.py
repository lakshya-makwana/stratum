from starlette.datastructures import Headers
from starlette.exceptions import HTTPException
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.core.errors import error_response
from app.ingestion import LIMIT

JSON_LIMIT = 1024 * 1024
UPLOAD_PATHS = {"/api/v1/datasets", "/api/v1/datasets/preview"}
MESSAGE = "Request too large. Use a file under 20 MB or a smaller request."


class BodyLimit:
    """Bound the actual request stream before JSON or multipart parsing finishes."""

    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or scope["method"] != "POST":
            await self.app(scope, receive, send)
            return
        limit = JSON_LIMIT
        if scope["path"].rstrip("/") in UPLOAD_PATHS:
            limit += LIMIT
        length = Headers(scope=scope).get("content-length")
        if length and int(length) > limit:
            await error_response(413, "request_too_large", MESSAGE)(scope, receive, send)
            return

        async def bounded() -> Message:
            nonlocal limit
            message = await receive()
            limit -= len(message.get("body", b""))
            if limit < 0:
                raise HTTPException(413, MESSAGE)
            return message

        await self.app(scope, bounded, send)
