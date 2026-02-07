from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from aria.api.exception_handlers import register_exception_handlers
from aria.api.lifespan import lifespan
from aria.api.middleware import RequestIDMiddleware
from aria.api.v1.endpoints.health import router as health_router
from aria.api.v1.router import api_router
from aria.core.config import settings
from aria.core.logging import get_logger

logger = get_logger(__name__)

app = FastAPI(
    title=settings.API_TITLE,
    version=settings.API_VERSION,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request ID middleware (after CORS)
app.add_middleware(RequestIDMiddleware)

# Register exception handlers
register_exception_handlers(app)

# Include routers
# Health router at root for k8s probes (/, /health)
app.include_router(health_router, tags=["health"])
# V1 API router with prefix
app.include_router(api_router, prefix="/v1")
