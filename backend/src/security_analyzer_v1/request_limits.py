"""Early ASGI request limits for private, memory-bound analysis payloads."""

from dataclasses import dataclass
from uuid import uuid4

from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from security_analyzer_v1.analysis.screenshot.limits import MAX_ENCODED_BYTES
from security_analyzer_v1.schemas import (
    MAX_MESSAGE_REQUEST_BODY_BYTES,
    MAX_QR_REQUEST_BODY_BYTES,
    ErrorBody,
    ErrorDetail,
    ErrorResponse,
)

QR_ANALYSIS_PATH = "/api/v1/analyses/qr"
MESSAGE_ANALYSIS_PATH = "/api/v1/analyses/message"
SCREENSHOT_ANALYSIS_PATH = "/api/v2/analyses/screenshot"


@dataclass(frozen=True, slots=True)
class RequestLimit:
    maximum_bytes: int
    field: str
    summary: str


REQUEST_LIMITS = {
    QR_ANALYSIS_PATH: RequestLimit(
        maximum_bytes=MAX_QR_REQUEST_BODY_BYTES,
        field="image_base64",
        summary="Choose a PNG or JPEG image no larger than 5 MiB.",
    ),
    MESSAGE_ANALYSIS_PATH: RequestLimit(
        maximum_bytes=MAX_MESSAGE_REQUEST_BODY_BYTES,
        field="body",
        summary="Submit a message containing no more than 20,000 characters.",
    ),
    SCREENSHOT_ANALYSIS_PATH: RequestLimit(
        maximum_bytes=MAX_ENCODED_BYTES,
        field="screenshot",
        summary="Choose a PNG or JPEG image no larger than 8 MiB.",
    ),
}


class RequestBodyTooLarge(Exception):
    """Internal control-flow signal; never includes submitted content."""


class AnalysisRequestBodyLimitMiddleware:
    """Reject oversized private analysis bodies before JSON parsing."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        limit = REQUEST_LIMITS.get(str(scope.get("path")))
        if scope["type"] != "http" or limit is None:
            await self.app(scope, receive, send)
            return

        request_id = uuid4().hex
        content_length = _content_length(scope)
        if content_length is not None and content_length > limit.maximum_bytes:
            await _send_too_large(scope, receive, send, request_id, limit)
            return

        received = 0
        response_started = False

        async def limited_receive() -> Message:
            nonlocal received
            message = await receive()
            if message["type"] == "http.request":
                received += len(message.get("body", b""))
                if received > limit.maximum_bytes:
                    raise RequestBodyTooLarge
            return message

        async def tracked_send(message: Message) -> None:
            nonlocal response_started
            if message["type"] == "http.response.start":
                response_started = True
            await send(message)

        try:
            await self.app(scope, limited_receive, tracked_send)
        except RequestBodyTooLarge:
            if response_started:
                raise
            await _send_too_large(scope, receive, send, request_id, limit)


def _content_length(scope: Scope) -> int | None:
    for name, value in scope.get("headers", []):
        if name.lower() == b"content-length":
            try:
                return int(value)
            except ValueError:
                return None
    return None


async def _send_too_large(
    scope: Scope,
    receive: Receive,
    send: Send,
    request_id: str,
    limit: RequestLimit,
) -> None:
    payload = ErrorResponse(
        error=ErrorBody(
            code="payload_too_large",
            message="The analysis request exceeds the allowed size.",
            request_id=request_id,
            details=[
                ErrorDetail(
                    field=limit.field,
                    message=limit.summary,
                    error_type="payload_too_large",
                )
            ],
        )
    )
    response = JSONResponse(
        status_code=413,
        content=payload.model_dump(mode="json"),
        headers={"X-Request-ID": request_id},
    )
    await response(scope, receive, send)
