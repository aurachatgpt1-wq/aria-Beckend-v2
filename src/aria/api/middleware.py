"""Middleware components for FastAPI application."""

import uuid
from typing import Callable

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from aria.core.logging import request_id_ctx

REQUEST_ID_HEADER = "X-Request-ID"


class RequestIDMiddleware(BaseHTTPMiddleware):
    """Middleware that handles request ID propagation.

    - Extracts existing request ID from header or generates a new UUID
    - Sets request ID in request.state for access in handlers
    - Sets request ID context variable for logging
    - Adds X-Request-ID header to response
    """

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Process the request with request ID tracking."""
        # Extract existing request ID or generate new one
        request_id = request.headers.get(REQUEST_ID_HEADER)
        if not request_id:
            request_id = str(uuid.uuid4())

        # Set request ID in request state for access in handlers
        request.state.request_id = request_id

        # Set context variable for logging
        token = request_id_ctx.set(request_id)

        try:
            # Process the request
            response = await call_next(request)

            # Add request ID to response headers
            response.headers[REQUEST_ID_HEADER] = request_id

            return response
        finally:
            # Reset context variable
            request_id_ctx.reset(token)
