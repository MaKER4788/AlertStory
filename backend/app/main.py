"""AlertStory FastAPI application skeleton."""

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config.settings import settings
from app.database.base import Base
from app.database.connection import engine
from app.routers import datasets, analysis, incidents, dashboard

# Import all models so SQLAlchemy's mapper registry is fully populated
# before create_all() is called.
import app.models  # noqa: F401

app = FastAPI(title="AlertStory", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(datasets.router, prefix="/api/v1/datasets", tags=["datasets"])
app.include_router(analysis.router, prefix="/api/v1/analysis", tags=["analysis"])
app.include_router(incidents.router, prefix="/api/v1/incidents", tags=["incidents"])
app.include_router(dashboard.router, prefix="/api/v1/dashboard", tags=["dashboard"])


@app.on_event("startup")
def create_tables():
    """Create database tables on startup (idempotent).

    Degraded gracefully when PostgreSQL is unavailable so the API and static
    frontend still serve; DB-dependent endpoints return clear errors instead
    of crashing the server.
    """
    try:
        Base.metadata.create_all(bind=engine)
    except Exception as exc:  # noqa: BLE001 — startup must not fail on DB downtime
        import logging

        logging.getLogger("uvicorn.error").warning(
            "Database unavailable at startup: %s. Tables will not be created "
            "until PostgreSQL is reachable.",
            exc,
        )


@app.get("/health")
def health():
    return {"status": "ok"}


# Serve the user-provided frontend (HTML/JS/CSS) from the same origin so the
# browser app can call the /api/v1 endpoints without CORS. API routes above are
# registered first so they take precedence over static files.
app.mount(
    "/",
    StaticFiles(directory=os.path.join(os.path.dirname(__file__), "..", "..", "frontend"), html=True),
    name="frontend",
)
