"""
PDF-related exception classes for AI CareBot.

This module defines exceptions specific to PDF processing operations.
"""

from typing import Dict, Any, Optional

from .base import CareBotException


class PDFProcessingError(CareBotException):
    """
    Exception raised for PDF processing errors.
    
    This exception is raised when PDF text extraction, parsing,
    or other processing operations fail.
    """
    
    def __init__(self, message: str, pdf_path: Optional[str] = None, details: Optional[Dict[str, Any]] = None):
        """
        Initialize PDF processing error.
        
        Args:
            message: Error message
            pdf_path: Path to the PDF file that caused the error
            details: Additional processing context
        """
        error_details = details or {}
        if pdf_path:
            error_details["pdf_path"] = pdf_path
            
        super().__init__(
            message=message,
            error_code="PDF_PROCESSING_ERROR",
            details=error_details
        )


class PDFValidationError(CareBotException):
    """
    Exception raised for PDF validation errors.
    
    This exception is raised when PDF files fail validation checks
    such as format validation, encryption checks, or content validation.
    """
    
    def __init__(
        self, 
        message: str, 
        pdf_path: Optional[str] = None, 
        validation_type: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ):
        """
        Initialize PDF validation error.
        
        Args:
            message: Error message
            pdf_path: Path to the PDF file that failed validation
            validation_type: Type of validation that failed
            details: Additional validation context
        """
        error_details = details or {}
        if pdf_path:
            error_details["pdf_path"] = pdf_path
        if validation_type:
            error_details["validation_type"] = validation_type
            
        super().__init__(
            message=message,
            error_code="PDF_VALIDATION_ERROR",
            details=error_details
        )


class PDFEncryptionError(PDFProcessingError):
    """Exception raised when attempting to process encrypted PDFs."""
    
    def __init__(self, message: Optional[str] = None, pdf_path: Optional[str] = None, details: Optional[Dict[str, Any]] = None):
        """
        Initialize PDF encryption error.
        
        Args:
            message: Error message (default provided)
            pdf_path: Path to the encrypted PDF
            details: Additional context
        """
        if message is None:
            message = "Cannot process encrypted PDF files"
            
        super().__init__(
            message=message,
            pdf_path=pdf_path,
            details=details
        )
        self.error_code = "PDF_ENCRYPTION_ERROR"


class PDFEmptyError(PDFProcessingError):
    """Exception raised when PDF has no extractable content."""
    
    def __init__(self, message: Optional[str] = None, pdf_path: Optional[str] = None, details: Optional[Dict[str, Any]] = None):
        """
        Initialize PDF empty error.
        
        Args:
            message: Error message (default provided)
            pdf_path: Path to the empty PDF
            details: Additional context
        """
        if message is None:
            message = "PDF contains no extractable text content"
            
        super().__init__(
            message=message,
            pdf_path=pdf_path,
            details=details
        )
        self.error_code = "PDF_EMPTY_ERROR"


class PDFCorruptedError(PDFProcessingError):
    """Exception raised when PDF file is corrupted or invalid."""
    
    def __init__(self, message: Optional[str] = None, pdf_path: Optional[str] = None, details: Optional[Dict[str, Any]] = None):
        """
        Initialize PDF corrupted error.
        
        Args:
            message: Error message (default provided)
            pdf_path: Path to the corrupted PDF
            details: Additional context
        """
        if message is None:
            message = "PDF file is corrupted or invalid"
            
        super().__init__(
            message=message,
            pdf_path=pdf_path,
            details=details
        )
        self.error_code = "PDF_CORRUPTED_ERROR"
