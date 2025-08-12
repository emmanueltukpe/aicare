"""
AI CareBot FastAPI Backend Application (Refactored)

This module contains the main FastAPI application for the AI CareBot
customer care agent system with proper layered architecture.
"""

from contextlib import asynccontextmanager
import logging
import sys
from typing import Any
from collections.abc import AsyncGenerator
from datetime import datetime, timezone

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from uvicorn import run

# Import configuration
from config import get_settings

# Import routes
from routes.health_routes import health_router
from routes.pdf_routes import pdf_router
from routes.query_routes import query_router

# Configure logging
# Cache settings at module level for performance
_settings = get_settings()

class UTCFormatter(logging.Formatter):
    def formatTime(self, record: logging.LogRecord, datefmt: str | None = None) -> str:
        dt = datetime.fromtimestamp(record.created, tz=timezone.utc)
        if datefmt:
            return dt.strftime(datefmt)
        else:
            return dt.isoformat()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
    ]
)
for handler in logging.getLogger().handlers:
    handler.setFormatter(UTCFormatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s"))
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Application lifespan manager.

    Handles startup and shutdown events for the FastAPI application.

    Args:
        app: FastAPI application instance
    """
    # Startup
    logger.info("Starting %s v%s", _settings.app_name, _settings.app_version)
    logger.info("Application startup completed successfully")

    yield

    # Shutdown
    logger.info("Application shutdown completed")


def create_app() -> FastAPI:
    """
    Create and configure FastAPI application.

    This function creates the FastAPI application instance and configures
    all middleware, routes, and settings using the layered architecture.

    Returns:
        FastAPI: Configured FastAPI application
    """
    # Create FastAPI app
    app = FastAPI(
        title=_settings.app_name,
        description="AI-powered customer care agent with RAG capabilities",
        version=_settings.app_version,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan
    )

    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=_settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE"],
        allow_headers=["*"],
    )
    logger.info("CORS middleware configured with origins: %s", _settings.cors_origins)

    # Add global exception handler
    @app.exception_handler(Exception)
    async def global_exception_handler(request: Any, exc: Exception) -> JSONResponse:  # type: ignore # noqa: F841
        """Global exception handler for unhandled errors."""
        logger.error("Unhandled exception: %s", exc, exc_info=True)
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error occurred"}
        )

    # Include routers
    app.include_router(health_router)
    logger.info("Health router included")
    app.include_router(pdf_router)
    logger.info("PDF router included")
    app.include_router(query_router)
    logger.info("Query router included")

    logger.info("FastAPI application created and configured")
    return app


# Create app instance
app = create_app()


if __name__ == "__main__":
    """Run the application directly."""
    run(
        "app:app",
        host=_settings.host,
        port=_settings.port,
        reload=_settings.reload,
        log_level=_settings.log_level.lower()
    )
