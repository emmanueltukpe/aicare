"""
Base exception classes for AI CareBot.

This module defines the base exception hierarchy for the application.
"""

from typing import Dict, Any, Optional


class CareBotException(Exception):
    """
    Base exception class for all AI CareBot related errors.
    
    This class provides a common interface for all custom exceptions
    in the application and includes additional context information.
    
    Attributes:
        message (str): Human-readable error message
        error_code (str): Machine-readable error code
        details (dict): Additional error context
    """
    
    def __init__(
        self, 
        message: str, 
        error_code: str = "CAREBOT_ERROR",
        details: Optional[Dict[str, Any]] = None
    ):
        """
        Initialize the base exception.
        
        Args:
            message: Human-readable error message
            error_code: Machine-readable error code
            details: Additional error context
        """
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.details = details or {}
    
    def __str__(self) -> str:
        """Return string representation of the exception."""
        return f"[{self.error_code}] {self.message}"
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert exception to dictionary format.
        
        Returns:
            dict: Exception data in dictionary format
        """
        return {
            "error_code": self.error_code,
            "message": self.message,
            "details": self.details
        }


class ValidationError(CareBotException):
    """Exception raised for validation errors."""
    
    def __init__(self, message: str, field: Optional[str] = None, details: Optional[Dict[str, Any]] = None):
        """
        Initialize validation error.
        
        Args:
            message: Error message
            field: Field that failed validation
            details: Additional validation context
        """
        error_details = details or {}
        if field:
            error_details["field"] = field
            
        super().__init__(
            message=message,
            error_code="VALIDATION_ERROR",
            details=error_details
        )


class ConfigurationError(CareBotException):
    """Exception raised for configuration errors."""
    
    def __init__(self, message: str, config_key: Optional[str] = None, details: Optional[Dict[str, Any]] = None):
        """
        Initialize configuration error.
        
        Args:
            message: Error message
            config_key: Configuration key that caused the error
            details: Additional configuration context
        """
        error_details = details or {}
        if config_key:
            error_details["config_key"] = config_key
            
        super().__init__(
            message=message,
            error_code="CONFIGURATION_ERROR",
            details=error_details
        )
