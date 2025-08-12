"""
File operation exception classes for AI CareBot.

This module defines exceptions specific to file operations.
"""

from typing import Dict, Any, Optional

from .base import CareBotException


class FileOperationError(CareBotException):
    """
    Exception raised for general file operation errors.
    
    This exception is raised when file operations such as reading,
    writing, or moving files fail.
    """
    
    def __init__(
        self, 
        message: str, 
        file_path: Optional[str] = None, 
        operation: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        """
        Initialize file operation error.
        
        Args:
            message: Error message
            file_path: Path to the file that caused the error
            operation: Type of operation that failed
            details: Additional operation context
        """
        error_details = details or {}
        if file_path:
            error_details["file_path"] = file_path
        if operation:
            error_details["operation"] = operation
            
        super().__init__(
            message=message,
            error_code="FILE_OPERATION_ERROR",
            details=error_details
        )


class FileNotFoundError(FileOperationError):
    """Exception raised when a required file is not found."""
    
    def __init__(self, message: Optional[str] = None, file_path: Optional[str] = None, details: Optional[Dict[str, Any]] = None):
        """
        Initialize file not found error.
        
        Args:
            message: Error message (default provided)
            file_path: Path to the missing file
            details: Additional context
        """
        if message is None and file_path:
            message = f"File not found: {file_path}"
        elif message is None:
            message = "Required file not found"
            
        super().__init__(
            message=message,
            file_path=file_path,
            operation="read",
            details=details
        )
        self.error_code = "FILE_NOT_FOUND_ERROR"


class FileSizeError(FileOperationError):
    """Exception raised for file size related errors."""
    
    def __init__(
        self, 
        message: Optional[str] = None, 
        file_path: Optional[str] = None, 
        file_size: Optional[int] = None,
        max_size: Optional[int] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        """
        Initialize file size error.
        
        Args:
            message: Error message (default provided)
            file_path: Path to the file
            file_size: Actual file size
            max_size: Maximum allowed size
            details: Additional context
        """
        error_details = details or {}
        if file_size is not None:
            error_details["file_size"] = file_size
        if max_size is not None:
            error_details["max_size"] = max_size
            
        if message is None:
            if file_size and max_size:
                message = f"File size ({file_size} bytes) exceeds maximum limit ({max_size} bytes)"
            else:
                message = "File size validation failed"
                
        super().__init__(
            message=message,
            file_path=file_path,
            operation="validate_size",
            details=error_details
        )
        self.error_code = "FILE_SIZE_ERROR"


class FilePermissionError(FileOperationError):
    """Exception raised for file permission errors."""
    
    def __init__(
        self, 
        message: Optional[str] = None, 
        file_path: Optional[str] = None, 
        operation: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        """
        Initialize file permission error.
        
        Args:
            message: Error message (default provided)
            file_path: Path to the file
            operation: Operation that was attempted
            details: Additional context
        """
        if message is None:
            if operation and file_path:
                message = f"Permission denied for {operation} operation on {file_path}"
            else:
                message = "File permission denied"
                
        super().__init__(
            message=message,
            file_path=file_path,
            operation=operation,
            details=details
        )
        self.error_code = "FILE_PERMISSION_ERROR"


class FileTypeError(FileOperationError):
    """Exception raised for invalid file type errors."""
    
    def __init__(
        self, 
        message: Optional[str] = None, 
        file_path: Optional[str] = None, 
        expected_type: Optional[str] = None,
        actual_type: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        """
        Initialize file type error.
        
        Args:
            message: Error message (default provided)
            file_path: Path to the file
            expected_type: Expected file type
            actual_type: Actual file type
            details: Additional context
        """
        error_details = details or {}
        if expected_type:
            error_details["expected_type"] = expected_type
        if actual_type:
            error_details["actual_type"] = actual_type
            
        if message is None:
            if expected_type and actual_type:
                message = f"Invalid file type. Expected {expected_type}, got {actual_type}"
            elif expected_type:
                message = f"Invalid file type. Expected {expected_type}"
            else:
                message = "Invalid file type"
                
        super().__init__(
            message=message,
            file_path=file_path,
            operation="validate_type",
            details=error_details
        )
        self.error_code = "FILE_TYPE_ERROR"
