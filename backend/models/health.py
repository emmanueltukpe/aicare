"""
Health check related models for AI CareBot.

This module defines Pydantic models for health check endpoints
and system status responses.
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class HealthResponse(BaseModel):
    """
    Health check response model.

    This model represents the response from health check endpoints,
    providing information about the application's current status.

    Attributes:
        status: Current application status (e.g., "healthy", "unhealthy")
        timestamp: Current timestamp when health check was performed
        version: Application version string
        uptime: Optional uptime duration string
    """

    status: str = Field(description="Application status")
    timestamp: datetime = Field(description="Current timestamp")
    version: str = Field(description="Application version")
    uptime: Optional[str] = Field(
        default=None, description="Application uptime duration")

    model_config = ConfigDict(
        json_encoders={
            datetime: lambda v: v.isoformat()
        },
        json_schema_extra={
            "example": {
                "status": "healthy",
                "timestamp": "2024-01-15T10:30:00Z",
                "version": "0.1.0",
                "uptime": "2 days, 3:45:12"
            }
        }
    )
