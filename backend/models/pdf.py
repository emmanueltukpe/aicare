"""
PDF processing models for AI CareBot.

This module defines Pydantic models for PDF upload, processing,
and validation operations.
"""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict


class PDFUploadResponse(BaseModel):
    """
    PDF upload response model.

    This model represents the response from PDF upload endpoints,
    providing detailed information about the upload and processing results.

    Attributes:
        status: Upload status (success/error)
        message: Status message
        filename: Original uploaded filename
        sanitized_filename: Sanitized filename used for storage
        file_size: File size in bytes
        num_pages: Number of pages in the PDF
        text_length: Length of extracted text
        num_chunks: Number of text chunks created
        chunks_file: Path to the saved chunks file
        timestamp: Processing timestamp
    """

    status: str = Field(description="Upload status")
    message: str = Field(description="Status message")
    filename: str = Field(description="Original uploaded filename")
    sanitized_filename: str = Field(
        description="Sanitized filename used for storage")
    file_size: int = Field(description="File size in bytes")
    num_pages: int = Field(description="Number of pages in PDF")
    text_length: int = Field(description="Length of extracted text")
    num_chunks: int = Field(description="Number of text chunks created")
    chunks_file: str = Field(description="Path to saved chunks file")
    timestamp: datetime = Field(description="Processing timestamp")

    model_config = ConfigDict(
        json_encoders={
            datetime: lambda v: v.isoformat()
        },
        json_schema_extra={
            "example": {
                "status": "success",
                "message": "PDF 'user_manual.pdf' processed successfully",
                "filename": "user_manual.pdf",
                "sanitized_filename": "user_manual.pdf",
                "file_size": 1048576,
                "num_pages": 25,
                "text_length": 15432,
                "num_chunks": 12,
                "chunks_file": "../data/chunks/user_manual_chunks.json",
                "timestamp": "2024-01-15T10:30:00Z"
            }
        }
    )


class PDFValidationResult(BaseModel):
    """
    PDF validation result model.

    This model represents the result of PDF file validation,
    including various checks and metadata.

    Attributes:
        is_valid: Whether the PDF passed all validation checks
        file_exists: Whether the file exists
        file_size: File size in bytes
        num_pages: Number of pages in the PDF
        is_encrypted: Whether the PDF is encrypted
        has_text: Whether the PDF contains extractable text
        error_message: Error message if validation failed
    """

    is_valid: bool = Field(description="Whether PDF passed validation")
    file_exists: bool = Field(description="Whether file exists")
    file_size: int = Field(description="File size in bytes")
    num_pages: int = Field(description="Number of pages")
    is_encrypted: bool = Field(description="Whether PDF is encrypted")
    has_text: bool = Field(description="Whether PDF contains extractable text")
    error_message: Optional[str] = Field(
        default=None, description="Error message if validation failed")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "is_valid": True,
                "file_exists": True,
                "file_size": 1048576,
                "num_pages": 25,
                "is_encrypted": False,
                "has_text": True,
                "error_message": None
            }
        }
    )


class PDFProcessingResult(BaseModel):
    """
    PDF processing result model.

    This model represents the result of PDF text extraction
    and chunking operations.

    Attributes:
        extracted_text: Full extracted text from PDF
        text_length: Length of extracted text
        chunks: List of text chunks
        num_chunks: Number of chunks created
        chunk_size: Size of each chunk in words
        overlap: Overlap between chunks in words
        processing_time: Time taken for processing
    """

    extracted_text: str = Field(description="Full extracted text from PDF")
    text_length: int = Field(description="Length of extracted text")
    chunks: List[str] = Field(description="List of text chunks")
    num_chunks: int = Field(description="Number of chunks created")
    chunk_size: int = Field(description="Size of each chunk in words")
    overlap: int = Field(description="Overlap between chunks in words")
    processing_time: float = Field(description="Processing time in seconds")

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "extracted_text": "This is the content of the PDF document with multiple paragraphs...",
                "text_length": 15432,
                "chunks": [
                    "First chunk of text containing the introduction...",
                    "Second chunk of text with overlapping content..."
                ],
                "num_chunks": 12,
                "chunk_size": 512,
                "overlap": 50,
                "processing_time": 2.34
            }
        }
    )
