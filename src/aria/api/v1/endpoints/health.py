"""Health check endpoints."""

import time

from fastapi import APIRouter

from aria.api.dependencies import SettingsDep

router = APIRouter()


@router.get("/")
@router.get("/health")
async def health_check(settings: SettingsDep):
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": settings.API_TITLE,
        "version": settings.API_VERSION,
        "timestamp": int(time.time()),
    }
