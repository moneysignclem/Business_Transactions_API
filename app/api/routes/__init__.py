from fastapi import APIRouter

from app.api.routes.analytics import router as analytics_router
from app.api.routes.ingestion import router as ingestion_router

api_router = APIRouter()
api_router.include_router(ingestion_router, prefix="/ingest")
api_router.include_router(analytics_router, prefix="/analytics")

__all__ = ["api_router"]

