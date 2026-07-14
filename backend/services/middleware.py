import time
from collections import defaultdict

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from config import settings

_ALWAYS_PUBLIC = {"/health", "/openapi.json", "/redoc"}
if settings.DEBUG:
    _ALWAYS_PUBLIC.add("/docs")

_RAG_PREFIX = "/rag"
_AUTH_PREFIX = "/auth"

class _RateLimiter:
    def __init__(self, max_requests: int, window_seconds: int):
        self._max = max_requests
        self._window = window_seconds
        self._log: dict[str, list[float]] = defaultdict(list)

    def check(self, key: str) -> tuple[bool, int]:
        now = time.time()
        cutoff = now - self._window
        calls = [t for t in self._log[key] if t > cutoff]
        self._log[key] = calls
        if len(calls) >= self._max:
            return False, 0
        self._log[key].append(now)
        return True, self._max - len(calls) - 1

_rag_limiter = _RateLimiter(settings.RATE_LIMIT_REQUESTS, settings.RATE_LIMIT_WINDOW)
_auth_limiter = _RateLimiter(settings.AUTH_RATE_LIMIT_REQUESTS, settings.AUTH_RATE_LIMIT_WINDOW)

class AuthRateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        path = request.url.path
        ip = request.client.host if request.client else "unknown"

        if path in _ALWAYS_PUBLIC or path.startswith("/static"):
            return await call_next(request)

        if path == "/docs" and not settings.DEBUG:
            return JSONResponse(status_code=404, content={"detail": "Not found"})

        if path.startswith(_AUTH_PREFIX):
            allowed, _ = _auth_limiter.check(ip)
            if not allowed:
                return JSONResponse(
                    status_code=429,
                    content={"detail": f"Too many auth attempts. Max {_auth_limiter._max} per {_auth_limiter._window}s."},
                    headers={"Retry-After": str(_auth_limiter._window)},
                )
            return await call_next(request)

        if path.startswith(_RAG_PREFIX):
            if settings.RAG_AUTH_ENABLED:
                if request.headers.get("X-API-Key", "") not in settings.API_KEYS:
                    return JSONResponse(
                        status_code=401,
                        content={"detail": "Invalid or missing X-API-Key header."},
                    )
            allowed, remaining = _rag_limiter.check(ip)
            if not allowed:
                return JSONResponse(
                    status_code=429,
                    content={"detail": f"Rate limit exceeded. Max {settings.RATE_LIMIT_REQUESTS} per {settings.RATE_LIMIT_WINDOW}s."},
                    headers={"Retry-After": str(settings.RATE_LIMIT_WINDOW)},
                )
            response = await call_next(request)
            response.headers["X-RateLimit-Remaining"] = str(remaining)
            response.headers["X-RateLimit-Limit"] = str(settings.RATE_LIMIT_REQUESTS)
            return response

        return await call_next(request)

class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
        if not settings.DEBUG:
            response.headers["Strict-Transport-Security"] = "max-age=63072000; includeSubDomains"
        return response
