"""
Custom exception classes for AI CareBot.

This module defines custom exceptions used throughout the application
for better error handling and debugging.
"""

from .base import CareBotException
from .pdf import PDFProcessingError, PDFValidationError
from .file import FileOperationError, FileNotFoundError, FileSizeError

__all__ = [
    "CareBotException",
    "PDFProcessingError",
    "PDFValidationError",
    "FileOperationError",
    "FileNotFoundError",
    "FileSizeError"
]
