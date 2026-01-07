from fastapi import FastAPI

from app.api.routes import api_router
from app.core.config import get_settings
from app.core.logging_config import configure_logging
from app.db.session import init_db

settings = get_settings()
configure_logging(settings.log_level)

app = FastAPI(title=settings.app_name)

# Initialize database schema on startup (suitable for small projects).
init_db()

app.include_router(api_router, prefix="/api")


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok"}

