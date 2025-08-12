"""
PDF processing controller for AI CareBot.

This module provides HTTP request/response handling for PDF
upload and processing endpoints.
"""

from datetime import datetime, timezone
from typing import Dict, Any, Optional
import logging

from fastapi import UploadFile, HTTPException, status

from models.pdf import PDFUploadResponse
from services.pdf_service import PDFService
from services.text_service import TextService
from config import Settings
from exceptions.pdf import PDFProcessingError, PDFValidationError
from exceptions.file import FileOperationError

logger = logging.getLogger(__name__)


class PDFController:
    """
    Controller class for PDF processing operations.

    This class handles HTTP requests for PDF upload, validation,
    and processing endpoints.

    Attributes:
        pdf_service: Service for PDF operations
        text_service: Service for text processing
        settings: Application settings
    """

    def __init__(
        self,
        pdf_service: PDFService,
        text_service: TextService,
        settings: Settings
    ):
        """
        Initialize the PDF controller.

        Args:
            pdf_service: Service for PDF operations
            text_service: Service for text processing
            settings: Application settings
        """
        self.pdf_service = pdf_service
        self.text_service = text_service
        self.settings = settings
        logger.debug("Initialized PDF controller")

    def _validate_upload_file(self, file: UploadFile) -> None:
        """
        Validate uploaded file before processing.

        Args:
            file: Uploaded file to validate

        Raises:
            HTTPException: If file validation fails
        """
        # Validate filename
        if not file.filename:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No filename provided"
            )

        # Validate file extension
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only PDF files are supported"
            )

        # Validate MIME type
        if file.content_type and not file.content_type.lower() in ['application/pdf', 'application/x-pdf']:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid file type. Only PDF files are supported"
            )

    def _get_file_size(self, file: UploadFile) -> int:
        """
        Get the size of an uploaded file.

        Args:
            file: Uploaded file

        Returns:
            int: File size in bytes

        Raises:
            HTTPException: If file size cannot be determined
        """
        file_size = getattr(file, 'size', None)

        if file_size is None:
            try:
                file.file.seek(0, 2)  # Seek to end
                file_size = file.file.tell()
                file.file.seek(0)  # Reset pointer
            except Exception:
                file_size = None

        if file_size is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Could not determine file size"
            )

        return file_size

    def _validate_file_size(self, file_size: int) -> None:
        """
        Validate file size against limits.

        Args:
            file_size: File size in bytes

        Raises:
            HTTPException: If file size is invalid
        """
        if file_size > self.settings.max_file_size:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"File size ({file_size} bytes) exceeds maximum limit of {self.settings.max_file_size} bytes"
            )

        if file_size == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File is empty"
            )

    async def upload_pdf_legacy(self, file: UploadFile) -> Dict[str, Any]:
        """
        Handle legacy PDF upload endpoint.

        This method provides backward compatibility with the original
        upload endpoint while using the new architecture.

        Args:
            file: Uploaded PDF file

        Returns:
            Dict[str, Any]: Upload status and metadata

        Raises:
            HTTPException: If upload or processing fails
        """
        logger.info(f"Processing legacy PDF upload: {file.filename}")

        try:
            # Basic validation
            self._validate_upload_file(file)
            file_size = self._get_file_size(file)
            self._validate_file_size(file_size)

            # Return placeholder response for backward compatibility
            return {
                "status": "success",
                "message": f"File '{file.filename}' uploaded successfully",
                "filename": file.filename,
                "size": file_size,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "note": "Document processing and embedding generation will be implemented in the next phase"
            }

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error in legacy upload: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to upload file"
            )

    async def upload_and_process_pdf(self, file: UploadFile) -> PDFUploadResponse:
        """
        Handle PDF upload with full processing.

        This method handles the complete PDF processing pipeline:
        validation, text extraction, chunking, and storage.

        Args:
            file: Uploaded PDF file

        Returns:
            PDFUploadResponse: Detailed processing results

        Raises:
            HTTPException: If upload or processing fails
        """
        temp_file_path = None

        try:
            safe_filename = file.filename or "uploaded.pdf"
            logger.info("Processing PDF upload: %s", safe_filename)
            # Validate uploaded file
            self._validate_upload_file(file)
            file_size = self._get_file_size(file)
            self._validate_file_size(file_size)
            # Read file content
            content = await file.read()
            # Create temporary file for processing
            temp_file_path = self.pdf_service.create_temp_pdf_file(
                safe_filename, content
            )
            # Validate PDF file
            validation_result = self.pdf_service.validate_pdf_file(
                temp_file_path)
            if not validation_result.is_valid:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid PDF file: {validation_result.error_message}"
                )
            # Extract text from PDF
            extracted_text = self.pdf_service.extract_text_from_pdf(
                temp_file_path)
            # Process text (clean and chunk)
            processing_result = self.text_service.process_text(
                text=extracted_text,
                chunk_size=self.settings.max_chunk_size,
                overlap=self.settings.chunk_overlap
            )
            # Save chunks
            sanitized_filename = self.pdf_service.sanitize_filename(
                safe_filename)
            chunks_filename = sanitized_filename.replace('.pdf', '_chunks')
            chunks_file_path = self.text_service.save_chunks(
                chunks=processing_result.chunks,
                filename=chunks_filename,
                metadata={
                    "source_filename": safe_filename,
                    "sanitized_filename": sanitized_filename,
                    "file_size": file_size,
                    "num_pages": validation_result.num_pages
                }
            )
            # Move temp file to permanent location
            self.pdf_service.move_temp_to_permanent(
                temp_file_path, sanitized_filename
            )
            temp_file_path = None  # Prevent cleanup since file was moved
            logger.info("Successfully processed PDF: %s", sanitized_filename)
            # Return detailed response
            return PDFUploadResponse(
                status="success",
                message=f"PDF '{safe_filename}' processed successfully",
                filename=safe_filename,
                sanitized_filename=sanitized_filename,
                file_size=file_size,
                num_pages=validation_result.num_pages,
                text_length=len(extracted_text),
                num_chunks=len(processing_result.chunks),
                chunks_file=chunks_file_path,
                timestamp=datetime.now()
            )

        except HTTPException:
            # Clean up temp file on HTTP exceptions
            self._cleanup_temp_file(temp_file_path)
            raise

        except (PDFProcessingError, PDFValidationError) as e:
            self._cleanup_temp_file(temp_file_path)
            logger.error(f"PDF processing error: {e}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"PDF processing failed: {str(e)}"
            )

        except FileOperationError as e:
            self._cleanup_temp_file(temp_file_path)
            logger.error(f"File operation error: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"File processing failed: {e.message}"
            )

        except Exception as e:
            self._cleanup_temp_file(temp_file_path)
            logger.error(
                f"Unexpected error processing PDF upload: {e}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An unexpected error occurred during PDF processing"
            )

    def _cleanup_temp_file(self, temp_file_path: Optional[str]) -> None:
        """
        Clean up temporary file if it exists.

        Args:
            temp_file_path: Path to temporary file
        """
        if temp_file_path:
            try:
                from pathlib import Path
                temp_path = Path(temp_file_path)
                if temp_path.exists():
                    temp_path.unlink()
                    logger.debug("Cleaned up temp file: %r", str(
                        temp_file_path).replace('\n', '_').replace('\r', '_'))
            except Exception as e:
                logger.warning(
                    "Failed to clean up temp file %s: %s", temp_file_path, e)

    def get_pdf_info(self, filename: str) -> Dict[str, Any]:
        """
        Get information about a stored PDF file.

        Args:
            filename: Name of the PDF file

        Returns:
            Dict[str, Any]: PDF file information

        Raises:
            HTTPException: If PDF info cannot be retrieved
        """
        try:
            pdf_info = self.pdf_service.get_pdf_info(filename)
            logger.debug("Retrieved PDF info for: %s", filename)
            return pdf_info

        except FileNotFoundError:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"PDF file not found: {filename}"
            )
        except Exception as e:
            logger.error("Error getting PDF info: %s", e)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to retrieve PDF information"
            )

    def list_pdfs(self) -> Dict[str, Any]:
        """
        List all stored PDF files.

        Returns:
            Dict[str, Any]: List of PDF files with metadata
        """
        try:
            pdf_files = self.pdf_service.pdf_repository.list_pdfs()
            storage_stats = self.pdf_service.pdf_repository.get_storage_stats()

            return {
                "files": pdf_files,
                "count": len(pdf_files),
                "storage_stats": storage_stats
            }

        except FileOperationError as e:
            logger.error("File operation error listing PDFs: %s", e)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Storage access failed: {e.message}"
            )
        except PermissionError:
            logger.error("Permission denied accessing PDF storage")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied to PDF storage"
            )
        except Exception as e:
            logger.error("Unexpected error listing PDFs: %s", e)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to list PDF files"
            )
