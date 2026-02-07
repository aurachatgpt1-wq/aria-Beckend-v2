"""Exception handlers for FastAPI application.

Provides OpenAI-compatible error response format.
"""

import logging

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from aria.core.exceptions import (
    AriaBaseError,
    ConfigurationError,
    DocumentProcessingError,
    GenerationError,
    OllamaConnectionError,
    RetrievalError,
    VectorStoreError,
)

logger = logging.getLogger(__name__)


def _get_request_id(request: Request) -> str:
    """Extract request ID from request state or return 'unknown'."""
    return getattr(request.state, "request_id", "unknown")


def _create_error_response(
    request: Request,
    error_type: str,
    message: str,
    status_code: int,
) -> JSONResponse:
    """Create OpenAI-compatible error response."""
    request_id = _get_request_id(request)
    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "type": error_type,
                "message": message,
                "code": status_code,
                "request_id": request_id,
            }
        },
    )


async def aria_base_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle base AriA errors."""
    assert isinstance(exc, AriaBaseError)
    logger.error(f"AriaBaseError: {exc.message}", extra={"details": exc.details})
    return _create_error_response(
        request,
        error_type="aria_error",
        message=exc.message,
        status_code=500,
    )


async def ollama_connection_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle Ollama connection errors."""
    assert isinstance(exc, OllamaConnectionError)
    logger.error(f"OllamaConnectionError: {exc.message}", extra={"details": exc.details})
    return _create_error_response(
        request,
        error_type="service_unavailable",
        message=f"LLM service unavailable: {exc.message}",
        status_code=503,
    )


async def vector_store_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle vector store errors."""
    assert isinstance(exc, VectorStoreError)
    logger.error(f"VectorStoreError: {exc.message}", extra={"details": exc.details})
    return _create_error_response(
        request,
        error_type="service_unavailable",
        message=f"Vector store error: {exc.message}",
        status_code=503,
    )


async def retrieval_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle retrieval errors."""
    assert isinstance(exc, RetrievalError)
    logger.error(f"RetrievalError: {exc.message}", extra={"details": exc.details})
    return _create_error_response(
        request,
        error_type="retrieval_error",
        message=f"Document retrieval failed: {exc.message}",
        status_code=500,
    )


async def generation_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle generation errors."""
    assert isinstance(exc, GenerationError)
    logger.error(f"GenerationError: {exc.message}", extra={"details": exc.details})
    return _create_error_response(
        request,
        error_type="generation_error",
        message=f"Response generation failed: {exc.message}",
        status_code=500,
    )


async def configuration_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle configuration errors."""
    assert isinstance(exc, ConfigurationError)
    logger.error(f"ConfigurationError: {exc.message}", extra={"details": exc.details})
    return _create_error_response(
        request,
        error_type="configuration_error",
        message=f"Configuration error: {exc.message}",
        status_code=500,
    )


async def document_processing_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle document processing errors."""
    assert isinstance(exc, DocumentProcessingError)
    logger.error(f"DocumentProcessingError: {exc.message}", extra={"details": exc.details})
    return _create_error_response(
        request,
        error_type="document_processing_error",
        message=f"Document processing failed: {exc.message}",
        status_code=400,
    )


async def http_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle HTTP exceptions with OpenAI-compatible format."""
    assert isinstance(exc, (HTTPException, StarletteHTTPException))
    logger.warning(f"HTTPException: {exc.status_code} - {exc.detail}")
    return _create_error_response(
        request,
        error_type="http_error",
        message=str(exc.detail) if exc.detail else "HTTP error occurred",
        status_code=exc.status_code,
    )


async def validation_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle request validation errors with OpenAI-compatible format."""
    assert isinstance(exc, RequestValidationError)
    errors = exc.errors()
    # Format validation errors into a readable message
    error_messages = []
    for error in errors:
        loc = " -> ".join(str(x) for x in error["loc"])
        msg = error["msg"]
        error_messages.append(f"{loc}: {msg}")

    message = "; ".join(error_messages) if error_messages else "Validation error"
    logger.warning(f"ValidationError: {message}")

    return _create_error_response(
        request,
        error_type="invalid_request_error",
        message=message,
        status_code=422,
    )


async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle unexpected exceptions."""
    logger.exception(f"Unexpected error: {exc}")
    return _create_error_response(
        request,
        error_type="internal_error",
        message="An unexpected error occurred",
        status_code=500,
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Register all exception handlers with the FastAPI application."""
    # HTTP and validation exceptions (override FastAPI defaults for consistent format)
    app.add_exception_handler(RequestValidationError, validation_error_handler)
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)

    # Register specific AriA exception handlers (most specific first)
    app.add_exception_handler(OllamaConnectionError, ollama_connection_error_handler)
    app.add_exception_handler(VectorStoreError, vector_store_error_handler)
    app.add_exception_handler(RetrievalError, retrieval_error_handler)
    app.add_exception_handler(GenerationError, generation_error_handler)
    app.add_exception_handler(ConfigurationError, configuration_error_handler)
    app.add_exception_handler(DocumentProcessingError, document_processing_error_handler)

    # Base AriaBaseError should be after specific subclasses
    app.add_exception_handler(AriaBaseError, aria_base_error_handler)

    # Generic exception handler for unexpected errors
    app.add_exception_handler(Exception, generic_exception_handler)
