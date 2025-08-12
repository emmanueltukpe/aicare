"""
PDF repository for AI CareBot.

This module provides the data access layer for PDF file operations,
including storage, retrieval, and metadata management.
"""

from pathlib import Path
from typing import List, Dict, Any
import logging

from .file_repository import FileRepository
from exceptions.pdf import PDFValidationError
from exceptions.file import FileNotFoundError

logger = logging.getLogger(__name__)


class PDFRepository(FileRepository):
    """
    Repository class for PDF file operations.
    
    This class extends FileRepository to provide PDF-specific
    file operations and metadata management.
    
    Attributes:
        pdf_directory: Directory for storing PDF files
    """
    
    def __init__(self, pdf_directory: str):
        """
        Initialize the PDF repository.
        
        Args:
            pdf_directory: Directory path for PDF storage
        """
        super().__init__(pdf_directory)
        self.pdf_directory = Path(pdf_directory)
        logger.debug("Initialized PDF repository with directory: %s", pdf_directory)
    
    def save_pdf(self, filename: str, content: bytes) -> str:
        """
        Save a PDF file to the repository.
        
        Args:
            filename: Name of the PDF file
            content: PDF file content as bytes
            
        Returns:
            str: Full path to the saved PDF file
            
        Raises:
            FileOperationError: If PDF cannot be saved
        """
        if not filename.lower().endswith('.pdf'):
            raise PDFValidationError(
                message="Filename must have .pdf extension",
                validation_type="extension",
                details={"filename": filename}
            )
        
        self.write_binary(filename, content)
        full_path = self.base_path / filename
        
        logger.info("Saved PDF file: %s", full_path)
        return str(full_path)
    
    def get_pdf_path(self, filename: str) -> str:
        """
        Get the full path to a PDF file.
        
        Args:
            filename: Name of the PDF file
            
        Returns:
            str: Full path to the PDF file
            
        Raises:
            FileNotFoundError: If PDF file doesn't exist
        """
        if not self.exists(filename):
            raise FileNotFoundError(
                message=f"PDF file not found: {filename}",
                file_path=str(self.base_path / filename)
            )
        
        return str(self.base_path / filename)
    
    def list_pdfs(self) -> List[str]:
        """
        List all PDF files in the repository.
        
        Returns:
            List[str]: List of PDF filenames
        """
        try:
            pdf_files = [
                f.name for f in self.base_path.iterdir()
                if f.is_file() and f.suffix.lower() == '.pdf'
            ]
            logger.debug("Found %d PDF files", len(pdf_files))
            return sorted(pdf_files)
        except Exception as e:
            logger.error("Failed to list PDF files: %s", e)
            return []
    
    def get_pdf_metadata(self, filename: str) -> Dict[str, Any]:
        """
        Get metadata for a PDF file.
        
        Args:
            filename: Name of the PDF file
            
        Returns:
            dict: PDF metadata including size, creation time, etc.
            
        Raises:
            FileNotFoundError: If PDF file doesn't exist
        """
        if not self.exists(filename):
            raise FileNotFoundError(
                message=f"PDF file not found: {filename}",
                file_path=str(self.base_path / filename)
            )
        
        full_path = self.base_path / filename
        stat = full_path.stat()
        
        metadata: Dict[str, Any] = {
            "filename": filename,
            "file_path": str(full_path),
            "file_size": stat.st_size,
            "created_time": stat.st_ctime,
            "modified_time": stat.st_mtime
        }
        
        logger.debug("Retrieved metadata for %s: %s", filename, metadata)
        return metadata
    
    def delete_pdf(self, filename: str) -> None:
        """
        Delete a PDF file from the repository.
        
        Args:
            filename: Name of the PDF file to delete
            
        Raises:
            FileOperationError: If PDF cannot be deleted
        """
        self.delete_file(filename)
        logger.info("Deleted PDF file: %s", filename)
    
    def create_temp_pdf_path(self, filename: str) -> str:
        """
        Create a temporary file path for PDF processing.
        
        Args:
            filename: Original filename
            
        Returns:
            str: Temporary file path
        """
        temp_filename = f"temp_{filename}"
        return str(self.base_path / temp_filename)
    
    def cleanup_temp_files(self) -> None:
        """
        Clean up temporary PDF files.
        
        This method removes all files starting with 'temp_' prefix
        from the PDF directory.
        """
        try:
            temp_files = [
                f for f in self.base_path.iterdir()
                if f.is_file() and f.name.startswith('temp_')
            ]
            
            for temp_file in temp_files:
                try:
                    temp_file.unlink()
                    logger.debug("Cleaned up temp file: %s", temp_file)
                except Exception as e:
                    logger.warning("Failed to clean up temp file %s: %s", temp_file, e)
            
            if temp_files:
                logger.info("Cleaned up %d temporary files", len(temp_files))
                
        except Exception as e:
            logger.error("Failed to cleanup temp files: %s", e)
    
    def validate_pdf_extension(self, filename: str) -> bool:
        """
        Validate that a filename has a PDF extension.
        
        Args:
            filename: Filename to validate
            
        Returns:
            bool: True if filename has .pdf extension
        """
        return filename.lower().endswith('.pdf')
    
    def get_storage_stats(self) -> Dict[str, Any]:
        """
        Get storage statistics for the PDF repository.
        
        Returns:
            dict: Storage statistics including file count and total size
        """
        try:
            pdf_files = self.list_pdfs()
            total_size: int = 0
            
            for filename in pdf_files:
                try:
                    total_size += self.get_file_size(filename)
                except Exception as e:
                    logger.warning("Failed to get size for %s: %s", filename, e)
            
            stats: Dict[str, Any] = {
                "total_files": len(pdf_files),
                "total_size_bytes": total_size,
                "total_size_mb": round(total_size / (1024 * 1024), 2),
                "directory": str(self.base_path)
            }
            
            logger.debug("PDF storage stats: %s", stats)
            return stats
            
        except Exception as e:
            logger.error("Failed to get storage stats: %s", e)
            return {
                "total_files": 0,
                "total_size_bytes": 0,
                "total_size_mb": 0.0,
                "directory": str(self.base_path),
                "error": str(e)
            }
