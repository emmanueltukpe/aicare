"""
General application models for AI CareBot.

This module defines Pydantic models for general application
responses and common data structures.
"""

from typing import List, Dict, Any
from pydantic import BaseModel, Field, ConfigDict


class WelcomeResponse(BaseModel):
    """
    Welcome message response model.

    This model represents the response from the root endpoint,
    providing basic information about the API and available endpoints.

    Attributes:
        message: Welcome message for the API
        version: Application version string
        endpoints: List of available API endpoints
    """

    message: str = Field(description="Welcome message")
    version: str = Field(description="Application version")
    endpoints: List[str] = Field(description="Available API endpoints")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "message": "Welcome to AI CareBot! Your AI-powered customer care agent is ready.",
                "version": "0.1.0",
                "endpoints": [
                    "/",
                    "/health",
                    "/docs",
                    "/redoc",
                    "/query",
                    "/upload",
                    "/upload-pdf"
                ]
            }
        }
    )


class ErrorResponse(BaseModel):
    """
    Standard error response model.

    This model provides a consistent structure for error responses
    across all API endpoints.

    Attributes:
        error_code: Machine-readable error code
        message: Human-readable error message
        details: Optional additional error details
    """

    error_code: str = Field(description="Machine-readable error code")
    message: str = Field(description="Human-readable error message")
    details: Dict[str, Any] = Field(
        default_factory=dict, description="Additional error details")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "error_code": "VALIDATION_ERROR",
                "message": "Invalid input provided",
                "details": {
                    "field": "filename",
                    "reason": "File extension must be .pdf"
                }
            }
        }
    )
