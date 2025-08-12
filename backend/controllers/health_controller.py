"""
Health check controller for AI CareBot.

This module provides HTTP request/response handling for health
and status endpoints.
"""
from datetime import datetime
from typing import Dict, Any
import logging
from models.health import HealthResponse
from models.general import WelcomeResponse
from config import Settings
from datetime import timezone
import PyPDF2
import platform
import sys

logger = logging.getLogger(__name__)


class HealthController:
    """
    Controller class for health check operations.

    This class handles HTTP requests for health checks and
    general application information endpoints.

    Attributes:
        settings: Application settings
        startup_time: Application startup timestamp
    """

    def __init__(self, settings: Settings):
        """
        Initialize the health controller.

        Args:
            settings: Application settings
        """
        self.settings = settings
        self.startup_time = datetime.now(timezone.utc)
        logger.debug("Initialized health controller")

    def get_welcome_message(self) -> WelcomeResponse:
        """
        Get welcome message with API information.

        Returns:
            WelcomeResponse: Welcome message and endpoint list
        """
        logger.debug("Generating welcome message")

        endpoints = [
            "/",
            "/health",
            "/docs",
            "/redoc",
            "/query",
            "/upload",
            "/upload-pdf"
        ]

        return WelcomeResponse(
            message=f"Welcome to {self.settings.app_name}! Your AI-powered customer care agent is ready.",
            version=self.settings.app_version,
            endpoints=endpoints
        )

    def get_health_status(self) -> HealthResponse:
        """
        Get current health status of the application.

        Returns:
            HealthResponse: Current health status with metadata
        """
        logger.debug("Checking application health")

        current_time = datetime.now(timezone.utc)
        uptime = str(current_time - self.startup_time)

        # In production, you might add additional health checks here:
        # - Database connectivity
        # - External service availability
        # - Disk space checks
        # - Memory usage checks

        return HealthResponse(
            status="healthy",
            timestamp=current_time,
            version=self.settings.app_version,
            uptime=uptime
        )

    def get_detailed_status(self) -> Dict[str, Any]:
        """
        Get detailed application status information.

        This method provides more comprehensive status information
        that might be useful for monitoring and debugging.

        Returns:
            dict: Detailed status information
        """
        logger.debug("Generating detailed status")

        current_time = datetime.now(timezone.utc)
        uptime_delta = current_time - self.startup_time

        status: Dict[str, Any] = {
            "application": {
                "name": self.settings.app_name,
                "version": self.settings.app_version,
                "status": "healthy",
                "debug_mode": self.settings.debug
            },
            "timing": {
                "current_time": current_time.isoformat(),
                "startup_time": self.startup_time.isoformat(),
                "uptime_seconds": uptime_delta.total_seconds(),
                "uptime_formatted": str(uptime_delta)
            },
            "config": {
                "host": self.settings.host,
                "port": self.settings.port,
                "log_level": self.settings.log_level,
                "max_file_size": self.settings.max_file_size,
                "max_chunk_size": self.settings.max_chunk_size
            },
            "directories": {
                "data_dir": str(self.settings.data_dir),
                "pdf_dir": str(self.settings.pdf_dir),
                "chunks_dir": str(self.settings.chunks_dir),
                "embeddings_dir": str(self.settings.embeddings_dir)
            }
        }
        return status

    def check_dependencies(self) -> Dict[str, Any]:
        """
        Check the status of application dependencies.

        Returns:
            dict: Dependency status information
        """
        logger.debug("Checking dependencies")

        dependencies: Dict[str, Any] = {
            "status": "checking",
            "checks": {}
        }
        # Check directory accessibility
        try:
            self.settings.data_dir.exists()
            dependencies["checks"]["data_directory"] = {
                "status": "healthy",
                "path": str(self.settings.data_dir),
                "exists": self.settings.data_dir.exists()
            }
        except Exception as e:
            dependencies["checks"]["data_directory"] = {
                "status": "error",
                "error": str(e)
            }
        # Check PDF processing capability
        try:
            dependencies["checks"]["pdf_processing"] = {
                "status": "healthy",
                "library": "PyPDF2",
                "version": getattr(PyPDF2, "__version__", "unknown")
            }
        except ImportError as e:
            dependencies["checks"]["pdf_processing"] = {
                "status": "error",
                "error": str(e)
            }
        try:
            dependencies["checks"]["text_processing"] = {
                "status": "healthy",
                "library": "re (built-in)"
            }
        except Exception as e:
            dependencies["checks"]["text_processing"] = {
                "status": "error",
                "error": str(e)
            }
        # Determine overall status
        all_healthy = all(
            check.get("status") == "healthy"
            for check in dependencies["checks"].values()
        )
        dependencies["status"] = "healthy" if all_healthy else "degraded"
        return dependencies

    def get_system_info(self) -> Dict[str, Any]:
        """
        Get system information for debugging purposes.

        Returns:
            dict: System information
        """

        logger.debug("Gathering system information")

        system_info: Dict[str, Any] = {
            "python": {
                "version": sys.version,
                "executable": sys.executable,
                "platform": platform.platform()
            },
            "system": {
                "machine": platform.machine(),
                "processor": platform.processor(),
                "architecture": platform.architecture(),
                "system": platform.system(),
                "release": platform.release()
            },
            "application": {
                "working_directory": str(self.settings.data_dir.parent),
                "config_source": "environment" if hasattr(self.settings, '_env_file') else "defaults"
            }
        }
        return system_info
