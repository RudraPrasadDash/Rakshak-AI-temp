"""FastAPI application factory for the Rakshak backend."""

from fastapi import FastAPI

from backend.app.api.health import router as health_router
from backend.app.api.incidents import router as incident_router
from backend.app.core.config import Settings, get_settings
from backend.app.core.exceptions import register_exception_handlers
from backend.app.core.logging import configure_logging
from backend.app.db.session import Database


def create_app(
    settings: Settings | None = None, database: Database | None = None
) -> FastAPI:
    """Create a configured FastAPI application instance."""

    resolved_settings = settings or get_settings()
    configure_logging(resolved_settings)

    app = FastAPI(title=resolved_settings.app_name)
    app.state.settings = resolved_settings
    app.state.database = database or Database(resolved_settings)
    app.state.database.create_schema()
    register_exception_handlers(app)
    app.include_router(health_router)
    app.include_router(incident_router)
    return app


app = create_app()
