
from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.logger import logger


def get_request_id(request: Request) -> str:
    return getattr(request.state, "request_id", "unknown")


async def http_exception_handler(
    request: Request,
    exc: StarletteHTTPException
):
    """Handle HTTP errors consistently."""

    request_id = get_request_id(request)

    error_codes = {
        404: "not_found",
        405: "method_not_allowed",
        413: "payload_too_large",
        502: "bad_gateway",
    }

    error_name = error_codes.get(
        exc.status_code,
        "http_error"
    )

    logger.warning(
        "HTTP exception occurred",
        extra={
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "status_code": exc.status_code,
        }
    )

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": error_name,
            "detail": exc.detail,
            "request_id": request_id,
        },
        headers=exc.headers,
    )


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):
    """Handle request validation errors consistently."""

    request_id = get_request_id(request)

    logger.warning(
        "Request validation failed",
        extra={
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "status_code": 422,
        }
    )

    return JSONResponse(
        status_code=422,
        content={
            "error": "validation_error",
            "detail": exc.errors(),
            "request_id": request_id,
        }
    )


async def global_exception_handler(
    request: Request,
    exc: Exception
):
    """Handle unexpected server errors consistently."""

    request_id = get_request_id(request)

    logger.error(
        "Unexpected application error",
        extra={
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "status_code": 500,
        },
        exc_info=exc,
    )

    return JSONResponse(
        status_code=500,
        content={
            "error": "internal_server_error",
            "detail": "An unexpected server error occurred",
            "request_id": request_id,
        }
    )
