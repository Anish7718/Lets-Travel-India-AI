from fastapi import FastAPI

from backend.app.api.v1.router import api_router
from backend.app.core.config import settings


app = FastAPI(
    title=settings.APP_NAME,
    description="AI-powered India Travel Intelligence Platform",
    version=settings.APP_VERSION,
)


@app.get("/", tags=["General"])
async def root():
    return {
        "message": "Welcome to Let's Travel India AI",
        "application": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "status": "running",
    }


app.include_router(
    api_router,
    prefix=settings.API_V1_PREFIX,
)