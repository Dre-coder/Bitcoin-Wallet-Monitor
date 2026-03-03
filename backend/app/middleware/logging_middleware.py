"""
Request logging middleware.
Logs all requests with unique IDs and timing information.
"""

import logging
import time
import uuid
from fastapi import Request

from app.logging_config import ContextFilter

logger = logging.getLogger(__name__)


async def logging_middleware(request: Request, call_next):
    """Log requests with unique request ID."""
    request_id = str(uuid.uuid4())[:8]
    ContextFilter.set_context(request_id=request_id)
    start_time = time.time()
    
    logger.info(
        f"{request.method} {request.url.path}",
        extra={
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "client_ip": request.client.host if request.client else "unknown",
        },
    )
    
    try:
        response = await call_next(request)
    except Exception as e:
        logger.error(
            f"Request failed: {str(e)}",
            extra={"request_id": request_id},
            exc_info=True,
        )
        raise
    finally:
        duration_ms = (time.time() - start_time) * 1000
        logger.info(
            f"{request.method} {request.url.path} - {response.status_code}",
            extra={
                "request_id": request_id,
                "status_code": response.status_code,
                "duration_ms": duration_ms,
            },
        )
        ContextFilter.clear_context()
    return response
