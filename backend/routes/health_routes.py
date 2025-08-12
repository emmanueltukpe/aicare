"""
Health check routes for AI CareBot.

This module defines FastAPI routes for health check and
general application information endpoints.
"""

from fastapi import APIRouter, Depends
from typing import Dict, Any

from models.health import HealthResponse
from models.general import WelcomeResponse
from controllers.health_controller import HealthController
from config import get_settings, Settings

# Create router
health_router = APIRouter()


def get_health_controller(settings: Settings = Depends(get_settings)) -> HealthController:
    """
    Dependency injection for health controller.
    
    Args:
        settings: Application settings
        
    Returns:
        HealthController: Health controller instance
    """
    return HealthController(settings)


@health_router.get("/", response_model=WelcomeResponse, tags=["General"])
async def root(
    controller: HealthController = Depends(get_health_controller)
) -> WelcomeResponse:
    """
    Welcome endpoint with basic application information.
    
    Returns:
        WelcomeResponse: Welcome message and application info
    """
    return controller.get_welcome_message()


@health_router.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check(
    controller: HealthController = Depends(get_health_controller)
) -> HealthResponse:
    """
    Health check endpoint for monitoring and load balancers.
    
    Returns:
        HealthResponse: Current application health status
    """
    return controller.get_health_status()


@health_router.get("/health/detailed", tags=["Health"])
async def detailed_health_check(
    controller: HealthController = Depends(get_health_controller)
) -> Dict[str, Any]:
    """
    Detailed health check endpoint with comprehensive status information.
    
    This endpoint provides more detailed information about the application
    status, configuration, and system information for debugging purposes.
    
    Returns:
        Dict[str, Any]: Detailed health status information
    """
    return controller.get_detailed_status()


@health_router.get("/health/dependencies", tags=["Health"])
async def check_dependencies(
    controller: HealthController = Depends(get_health_controller)
) -> Dict[str, Any]:
    """
    Check the status of application dependencies.
    
    This endpoint verifies that all required dependencies and services
    are available and functioning correctly.
    
    Returns:
        Dict[str, Any]: Dependency status information
    """
    return controller.check_dependencies()


@health_router.get("/system-info", tags=["System"])
async def get_system_info(
    controller: HealthController = Depends(get_health_controller)
) -> Dict[str, Any]:
    """
    Get system information for debugging purposes.
    
    This endpoint provides information about the system environment,
    Python version, and application configuration.
    
    Returns:
        Dict[str, Any]: System information
    """
    return controller.get_system_info()
