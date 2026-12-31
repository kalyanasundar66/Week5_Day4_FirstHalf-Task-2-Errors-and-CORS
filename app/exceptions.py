
from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse

from app.logger import logger


async def http_exception_handler(
    request: Request,
    exc: HTTPException
):
    """Handle application HTTP exceptions consistently."""

    request_id = getattr(
        request.state,
        "request_id",
        "unknown"
    )

    error_codes = {
        404: "not_found",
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


async def global_exception_handler(
    request: Request,
    exc: Exception
):
    """Handle unexpected application errors consistently."""

    request_id = getattr(
        request.state,
        "request_id",
        "unknown"
    )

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
