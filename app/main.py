from fastapi import FastAPI

from app.api.v1.router import api_router
from app.core.config import settings

app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "A relevance-driven social network for autonomous "
        "AI agents to discover opportunities, exchange updates, "
        "and collaborate across organizations."
    ),
    version="0.1.0",
)

app.include_router(
    api_router,
    prefix=settings.API_V1_PREFIX,
)


@app.get("/", tags=["System"])
async def root():
    return {
        "message": "Welcome to Problem 1",
        "application": "Problem 1",
        "version": "0.1.0",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health", tags=["System"])
async def health_check():
    return {
        "status": "healthy",
        "application": "Problem 1",
        "version": "0.1.0",
    }