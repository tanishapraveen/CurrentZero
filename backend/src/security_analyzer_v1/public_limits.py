"""Bounded public guest request admission, without retaining raw IP addresses."""

import hashlib
import hmac
import threading
from collections import OrderedDict
from collections.abc import Callable
from time import monotonic

from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Receive, Scope, Send


class PublicApiRateLimitMiddleware:
    """Single-worker fixed windows; reject rather than evict active identities."""

    def __init__(
        self,
        app: ASGIApp,
        *,
        secret: str,
        limit: int = 120,
        capacity: int = 10_000,
        clock: Callable[[], float] = monotonic,
    ) -> None:
        self.app = app
        self._key = secret.encode("utf-8")
        self._limit = limit
        self._capacity = capacity
        self._clock = clock
        self._windows: OrderedDict[bytes, tuple[float, int]] = OrderedDict()
        self._lock = threading.Lock()

    def _admit(self, address: str) -> bool:
        identity = self._identity(address)
        now = self._clock()
        with self._lock:
            while self._windows:
                _, (started, _) = next(iter(self._windows.items()))
                if now - started < 60:
                    break
                self._windows.popitem(last=False)
            existing = self._windows.get(identity)
            if existing is None:
                if len(self._windows) >= self._capacity:
                    return False
                self._windows[identity] = (now, 1)
                return True
            started, count = existing
            if count >= self._limit:
                return False
            self._windows[identity] = (started, count + 1)
            return True

    def _identity(self, address: str) -> bytes:
        return hmac.digest(self._key, address.encode("utf-8"), hashlib.sha256)

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or not scope.get("path", "").startswith("/api/"):
            await self.app(scope, receive, send)
            return
        # Uvicorn trusts forwarded addresses only from the local reverse proxy.
        # Do not read caller-controlled X-Forwarded-For here.
        client = scope.get("client")
        address = str(client[0]) if client else "unavailable"
        if self._admit(address):
            scope.setdefault("state", {})["public_admission_identity"] = self._identity(
                address
            ).hex()
            await self.app(scope, receive, send)
            return
        response = JSONResponse(
            status_code=429,
            content={
                "error": {
                    "code": "rate_limited",
                    "message": "Please wait a minute, then try again.",
                    "request_id": "public-admission",
                    "details": [],
                }
            },
            headers={"Retry-After": "60", "Cache-Control": "no-store"},
        )
        await response(scope, receive, send)
