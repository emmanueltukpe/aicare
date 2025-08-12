"""
PDF processing service for AI CareBot.

This module provides business logic for PDF processing operations,
including validation, text extraction, and file management.
"""

import re
import uuid
from pathlib import Path
from typing import Dict, Any
import logging

from PyPDF2 import PdfReader
from PyPDF2.errors import PdfReadError

from repositories.pdf_repository import PDFRepository
from models.pdf import PDFValidationResult
from exceptions.pdf import (
    PDFProcessingError,
    PDFValidationError,
    PDFEncryptionError,
    PDFEmptyError,
    PDFCorruptedError
)

logger = logging.getLogger(__name__)


class PDFService:
    """
    Service class for PDF processing operations.

    This class provides business logic for PDF validation, text extraction,
    and file management operations.

    Attributes:
        pdf_repository: Repository for PDF file operations
    """

    def __init__(self, pdf_repository: PDFRepository):
        """
        Initialize the PDF service.

        Args:
            pdf_repository: Repository for PDF file operations
        """
        self.pdf_repository = pdf_repository
        logger.debug("Initialized PDF service")

    def sanitize_filename(self, filename: str) -> str:
        """
        Sanitize filename to prevent directory traversal and invalid characters.

        Args:
            filename: Original filename

        Returns:
            str: Sanitized filename
        """
        # Remove path components and keep only the filename
        filename = Path(filename).name

        # Remove or replace invalid characters
        filename = re.sub(r'[<>:"/\\|?*]', '_', filename)

        # Remove multiple consecutive underscores
        filename = re.sub(r'_+', '_', filename)

        # Ensure filename is not empty and has .pdf extension
        if not filename or filename == '.pdf':
            filename = f"document_{uuid.uuid4().hex[:8]}.pdf"
        elif not filename.lower().endswith('.pdf'):
            filename = f"{filename}.pdf"

        logger.debug(f"Sanitized filename: {filename}")
        return filename

    def validate_pdf_file(self, file_path: str) -> PDFValidationResult:
        """
        Validate a PDF file and return detailed results.

        Args:
            file_path: Path to the PDF file

        Returns:
            PDFValidationResult: Validation results with metadata
        """
        file_path_obj = Path(file_path)

        validation_result = PDFValidationResult(
            is_valid=False,
            file_exists=file_path_obj.exists(),
            file_size=0,
            num_pages=0,
            is_encrypted=False,
            has_text=False,
            error_message=None
        )

        try:
            if not file_path_obj.exists():
                validation_result.error_message = "File does not exist"
                return validation_result

            validation_result.file_size = file_path_obj.stat().st_size

            with open(file_path_obj, 'rb') as file:
                pdf_reader = PdfReader(file)

                validation_result.is_encrypted = pdf_reader.is_encrypted
                validation_result.num_pages = len(pdf_reader.pages)

                if validation_result.is_encrypted:
                    validation_result.error_message = "PDF is encrypted"
                    return validation_result

                if validation_result.num_pages == 0:
                    validation_result.error_message = "PDF has no pages"
                    return validation_result

                # Check if PDF has extractable text
                sample_text = ""
                for page in pdf_reader.pages[:3]:  # Check first 3 pages
                    try:
                        page_text = page.extract_text()
                        if page_text.strip():
                            sample_text += page_text
                            break
                    except Exception:
                        continue

                validation_result.has_text = bool(sample_text.strip())

                if not validation_result.has_text:
                    validation_result.error_message = "PDF contains no extractable text"
                    return validation_result

                validation_result.is_valid = True
                logger.info(f"PDF validation successful: {file_path_obj}")

        except Exception as e:
            # Handle PyPDF2 errors and other exceptions
            if "PdfReadError" in str(type(e)):
                logger.error(f"PyPDF2 read error for {file_path_obj}: {e}")
                validation_result.error_message = f"Invalid or corrupted PDF: {e}"
            else:
                logger.error(f"Validation error for {file_path_obj}: {e}")
                validation_result.error_message = f"Validation error: {e}"

        return validation_result

    def extract_text_from_pdf(self, file_path: str) -> str:
        """
        Extract text from a PDF file.

        Args:
            file_path: Path to the PDF file

        Returns:
            str: Extracted text content

        Raises:
            PDFProcessingError: If text extraction fails
        """
        file_path_obj = Path(file_path)

        if not file_path_obj.exists():
            raise PDFProcessingError(
                message="PDF file not found",
                pdf_path=str(file_path_obj)
            )

        if not file_path_obj.suffix.lower() == '.pdf':
            raise PDFValidationError(
                message="File is not a PDF",
                pdf_path=str(file_path_obj),
                validation_type="extension"
            )

        logger.info(f"Extracting text from PDF: {file_path_obj}")

        try:
            text_content = ""

            with open(file_path_obj, 'rb') as file:
                pdf_reader = PdfReader(file)

                # Check if PDF is encrypted
                if pdf_reader.is_encrypted:
                    raise PDFEncryptionError(pdf_path=str(file_path_obj))

                num_pages = len(pdf_reader.pages)
                logger.info(f"PDF has {num_pages} pages")

                if num_pages == 0:
                    raise PDFEmptyError(
                        message="PDF has no pages",
                        pdf_path=str(file_path_obj)
                    )

                # Extract text from each page
                for page_num, page in enumerate(pdf_reader.pages, 1):
                    try:
                        page_text = page.extract_text()
                        if page_text.strip():
                            text_content += f"\n--- Page {page_num} ---\n"
                            text_content += page_text
                            text_content += "\n"
                        else:
                            logger.warning(f"No text found on page {page_num}")
                    except Exception as e:
                        logger.warning(
                            f"Error extracting text from page {page_num}: {e}")
                        continue

            # Clean up the extracted text
            text_content = text_content.strip()

            if not text_content:
                raise PDFEmptyError(
                    message="No text could be extracted from the PDF",
                    pdf_path=str(file_path_obj)
                )

            logger.info(
                f"Successfully extracted {len(text_content)} characters from PDF")
            return text_content

        except (PDFProcessingError, PDFValidationError):
            # Re-raise our custom exceptions
            raise
        except PdfReadError as e:
            logger.error(f"PyPDF2 read error: {e}")
            raise PDFCorruptedError(
                message=f"Invalid or corrupted PDF file: {e}",
                pdf_path=str(file_path_obj)
            )
        except Exception as e:
            logger.error(f"Unexpected error extracting text from PDF: {e}")
            raise PDFProcessingError(
                message=f"Failed to extract text from PDF: {e}",
                pdf_path=str(file_path_obj)
            )

    def save_pdf_file(self, filename: str, content: bytes) -> str:
        """
        Save a PDF file to the repository.

        Args:
            filename: Original filename
            content: PDF file content

        Returns:
            str: Path to the saved PDF file

        Raises:
            PDFProcessingError: If PDF cannot be saved
        """
        try:
            sanitized_filename = self.sanitize_filename(filename)
            saved_path = self.pdf_repository.save_pdf(
                sanitized_filename, content)

            logger.info(f"Saved PDF file: {saved_path}")
            return saved_path

        except Exception as e:
            logger.error(f"Failed to save PDF file {filename}: {e}")
            raise PDFProcessingError(
                message=f"Failed to save PDF file: {e}",
                pdf_path=filename
            )

    def create_temp_pdf_file(self, filename: str, content: bytes) -> str:
        """
        Create a temporary PDF file for processing.

        Args:
            filename: Original filename
            content: PDF file content

        Returns:
            str: Path to the temporary PDF file

        Raises:
            PDFProcessingError: If temporary file cannot be created
        """
        try:
            sanitized_filename = self.sanitize_filename(filename)
            temp_path = self.pdf_repository.create_temp_pdf_path(
                sanitized_filename)

            # Write content to temporary file
            with open(temp_path, 'wb') as f:
                f.write(content)

            logger.debug(f"Created temporary PDF file: {temp_path}")
            return temp_path

        except Exception as e:
            logger.error(f"Failed to create temporary PDF file: {e}")
            raise PDFProcessingError(
                message=f"Failed to create temporary PDF file: {e}",
                pdf_path=filename
            )

    def move_temp_to_permanent(self, temp_path: str, final_filename: str) -> str:
        """
        Move a temporary PDF file to permanent storage.

        Args:
            temp_path: Path to temporary file
            final_filename: Final filename for permanent storage

        Returns:
            str: Path to the permanent file

        Raises:
            PDFProcessingError: If file cannot be moved
        """
        try:
            sanitized_filename = self.sanitize_filename(final_filename)
            final_path = self.pdf_repository.base_path / sanitized_filename

            # Move file from temp to permanent location
            Path(temp_path).rename(final_path)

            logger.info(f"Moved PDF from {temp_path} to {final_path}")
            return str(final_path)

        except Exception as e:
            logger.error(f"Failed to move PDF file: {e}")
            raise PDFProcessingError(
                message=f"Failed to move PDF file: {e}",
                pdf_path=temp_path
            )

    def cleanup_temp_files(self) -> None:
        """
        Clean up temporary PDF files.

        This method removes all temporary files from the PDF repository.
        """
        try:
            self.pdf_repository.cleanup_temp_files()
            logger.info("Cleaned up temporary PDF files")
        except Exception as e:
            logger.error(f"Failed to cleanup temporary files: {e}")

    def get_pdf_info(self, filename: str) -> Dict[str, Any]:
        """
        Get information about a PDF file.

        Args:
            filename: Name of the PDF file

        Returns:
            Dict[str, Any]: PDF file information

        Raises:
            PDFProcessingError: If PDF info cannot be retrieved
        """
        try:
            metadata = self.pdf_repository.get_pdf_metadata(filename)
            pdf_path = self.pdf_repository.get_pdf_path(filename)

            # Add validation results
            validation_result = self.validate_pdf_file(pdf_path)

            info: Dict[str, Any] = {
                **metadata,
                "validation": validation_result.model_dump()
            }

            logger.debug("Retrieved PDF info for %s", filename)
            return info

        except Exception as e:
            logger.error("Failed to get PDF info for %s: %s", filename, e)
            raise PDFProcessingError(
                message=f"Failed to get PDF information: {e}",
                pdf_path=filename
            )
