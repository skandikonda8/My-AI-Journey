
from fastapi import FastAPI

from app.core.config import settings
from app.api.v1.routes import documents, health, auth


app = FastAPI(
    title=settings.app_name,
    version="0.2.0",
    debug=settings.debug
)

app.include_router(
    documents.router,
    prefix="/api/v1"
)

app.include_router(
    health.router,
    prefix="/api/v1"
)

app.include_router(
    auth.router,
    prefix="/api/v1"
)

@app.get("/")
async def root():
    return {
        "message": f"Welcome to {settings.app_name}",
        "environment": settings.app_env,
        "status": "running"
    }
