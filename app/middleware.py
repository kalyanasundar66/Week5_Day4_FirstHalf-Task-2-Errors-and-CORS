
import time
import uuid

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

from app.logger import logger


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Add request IDs and log every HTTP request."""

    async def dispatch(self, request: Request, call_next):

        # Generate unique request ID
        request_id = uuid.uuid4().hex[:12]

        request.state.request_id = request_id

        # Start request timer
        start_time = time.perf_counter()

        status_code = 500

        try:
            response = await call_next(request)
            status_code = response.status_code

            # Return request ID in response headers
            response.headers["X-Request-ID"] = request_id

            return response

        except Exception:
            raise

        finally:
            duration_ms = round(
                (time.perf_counter() - start_time) * 1000,
                2
            )

            logger.info(
                "HTTP request completed",
                extra={
                    "request_id": request_id,
                    "method": request.method,
                    "path": request.url.path,
                    "status_code": status_code,
                    "duration_ms": duration_ms,
                }
            )


# Only these origins are allowed
ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:5500",
]
