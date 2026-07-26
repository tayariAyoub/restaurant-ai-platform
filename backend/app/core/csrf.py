from collections.abc import Awaitable, Callable
from urllib.parse import urlparse

from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from app.core.config import configured_frontend_origin, settings


SAFE_METHODS = {"GET", "HEAD", "OPTIONS", "TRACE"}
ADMIN_CSRF_REJECTION_DETAIL = "Cross-site admin request rejected"


def _normalize_origin(value: str) -> str | None:
    parsed = urlparse(value.strip())
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return None
    return f"{parsed.scheme.lower()}://{parsed.netloc.lower()}"


def _admin_api_prefix() -> str:
    api_prefix = f"/{settings.api_prefix.strip('/')}" if settings.api_prefix else ""
    return f"{api_prefix}/admin"


def _is_admin_api_path(path: str) -> bool:
    admin_prefix = _admin_api_prefix()
    return path == admin_prefix or path.startswith(f"{admin_prefix}/")


def _trusted_frontend_origin() -> str | None:
    origin = configured_frontend_origin(settings)
    if origin == "*":
        return None
    return _normalize_origin(origin)


def _header_origin(request: Request, header_name: str) -> str | None:
    value = request.headers.get(header_name, "")
    if not value or value.lower() == "null":
        return None
    return _normalize_origin(value)


def _has_trusted_origin_or_referer(request: Request) -> bool:
    trusted_origin = _trusted_frontend_origin()
    if not trusted_origin:
        return False
    request_origin = _header_origin(request, "origin")
    if request_origin:
        return request_origin == trusted_origin
    referer_origin = _header_origin(request, "referer")
    return referer_origin == trusted_origin


def _should_check_csrf(request: Request) -> bool:
    if not settings.auth_cookie_enabled:
        return False
    if request.method.upper() in SAFE_METHODS:
        return False
    if not _is_admin_api_path(request.url.path):
        return False
    if request.headers.get("authorization"):
        return False
    return bool(request.cookies.get(settings.auth_cookie_name))


async def csrf_origin_middleware(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    if not _should_check_csrf(request):
        return await call_next(request)
    if _has_trusted_origin_or_referer(request):
        return await call_next(request)
    return JSONResponse(
        {"detail": ADMIN_CSRF_REJECTION_DETAIL},
        status_code=403,
    )
