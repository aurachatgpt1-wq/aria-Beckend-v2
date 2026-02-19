"""Router aggregation for API v1.

This module centralizes all v1 endpoint routers for cleaner mounting.
"""

from fastapi import APIRouter

from aria.api.v1.endpoints.chat import router as chat_router
from aria.api.v1.endpoints.health import router as health_router
from aria.api.v1.endpoints.debug import router as debug_router
from aria.api.v1.endpoints.diagnostics import router as diagnostics_router
from aria.api.v1.endpoints.images import router as images_router

api_router = APIRouter()

# Include endpoint routers
api_router.include_router(chat_router, tags=["chat"])
api_router.include_router(health_router, tags=["health"])
api_router.include_router(debug_router, tags=["debug"])
api_router.include_router(diagnostics_router, tags=["diagnostics"])
api_router.include_router(images_router, tags=["images"])
