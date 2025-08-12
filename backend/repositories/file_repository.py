"""
File repository for AI CareBot.

This module provides the data access layer for file operations,
including reading, writing, and managing files on the filesystem.
"""

import shutil
from pathlib import Path
import logging

from exceptions.file import (
    FileOperationError,
    FileNotFoundError,
    FilePermissionError
)

logger = logging.getLogger(__name__)


class FileRepository:
    """
    Repository class for file operations.
    
    This class provides a data access layer for file operations,
    abstracting filesystem interactions and providing error handling.
    
    Attributes:
        base_path: Base directory path for file operations
    """
    
    def __init__(self, base_path: str = "."):
        """
        Initialize the file repository.
        
        Args:
            base_path: Base directory path for file operations
        """
        self.base_path = Path(base_path)
        self._ensure_directory_exists(self.base_path)
    
    def _ensure_directory_exists(self, directory: Path) -> None:
        """
        Ensure that a directory exists, creating it if necessary.
        
        Args:
            directory: Directory path to check/create
            
        Raises:
            FileOperationError: If directory cannot be created
        """
        try:
            directory.mkdir(parents=True, exist_ok=True)
            logger.debug("Ensured directory exists: %s", directory)
        except Exception as e:
            logger.error("Failed to create directory %s: %s", directory, e)
            raise FileOperationError(
                message=f"Failed to create directory: {directory}",
                file_path=str(directory),
                operation="create_directory",
                details={"error": str(e)}
            )
    
    def exists(self, file_path: str) -> bool:
        """
        Check if a file exists.
        
        Args:
            file_path: Path to the file
            
        Returns:
            bool: True if file exists, False otherwise
        """
        full_path = self.base_path / file_path
        return full_path.exists()
    
    def get_file_size(self, file_path: str) -> int:
        """
        Get the size of a file in bytes.
        
        Args:
            file_path: Path to the file
            
        Returns:
            int: File size in bytes
            
        Raises:
            FileNotFoundError: If file doesn't exist
            FileOperationError: If size cannot be determined
        """
        full_path = self.base_path / file_path
        
        if not full_path.exists():
            raise FileNotFoundError(file_path=str(full_path))
        
        try:
            size = full_path.stat().st_size
            logger.debug("File size for %s: %d bytes", full_path, size)
            return size
        except Exception as e:
            logger.error("Failed to get file size for %s: %s", full_path, e)
            raise FileOperationError(
                message=f"Failed to get file size",
                file_path=str(full_path),
                operation="get_size",
                details={"error": str(e)}
            )
    
    def read_binary(self, file_path: str) -> bytes:
        """
        Read a file in binary mode.
        
        Args:
            file_path: Path to the file
            
        Returns:
            bytes: File content as bytes
            
        Raises:
            FileNotFoundError: If file doesn't exist
            FileOperationError: If file cannot be read
        """
        full_path = (self.base_path / file_path).resolve()
        base_path_resolved = self.base_path.resolve()

        # Prevent path traversal by ensuring full_path is within base_path
        if not str(full_path).startswith(str(base_path_resolved)):
            logger.error("Path traversal attempt detected: %s", full_path)
            raise FileOperationError(
                message="Path traversal detected",
                file_path=str(full_path),
                operation="read",
                details={"error": "Attempted access outside base directory"}
            )

        if not full_path.exists():
            raise FileNotFoundError(file_path=str(full_path))
        
        try:
            with open(full_path, 'rb') as f:
                content = f.read()
            logger.debug("Read %d bytes from %s", len(content), full_path)
            return content
        except PermissionError as e:
            logger.error("Permission denied reading %s: %s", full_path, e)
            raise FilePermissionError(
                file_path=str(full_path),
                operation="read",
                details={"error": str(e)}
            )
        except Exception as e:
            logger.error("Failed to read file %s: %s", full_path, e)
            raise FileOperationError(
                message=f"Failed to read file",
                file_path=str(full_path),
                operation="read",
                details={"error": str(e)}
            )
    
    def write_binary(self, file_path: str, content: bytes) -> None:
        """
        Write content to a file in binary mode.
        
        Args:
            file_path: Path to the file
            content: Content to write as bytes
            
        Raises:
            FileOperationError: If file cannot be written
        """
        full_path = (self.base_path / file_path).resolve()
        base_path_resolved = self.base_path.resolve()

        # Prevent path traversal by ensuring full_path is within base_path
        if not str(full_path).startswith(str(base_path_resolved)):
            logger.error("Path traversal attempt detected: %s", full_path)
            raise FileOperationError(
                message="Path traversal detected",
                file_path=str(full_path),
                operation="write",
                details={"error": "Attempted access outside base directory"}
            )
        # Ensure parent directory exists
        self._ensure_directory_exists(full_path.parent)
        
        try:
            with open(full_path, 'wb') as f:
                f.write(content)
            logger.debug("Wrote %d bytes to %s", len(content), full_path)
        except PermissionError as e:
            logger.error("Permission denied writing to %s: %s", full_path, e)
            raise FilePermissionError(
                file_path=str(full_path),
                operation="write",
                details={"error": str(e)}
            )
        except Exception as e:
            logger.error("Failed to write file %s: %s", full_path, e)
            raise FileOperationError(
                message=f"Failed to write file",
                file_path=str(full_path),
                operation="write",
                details={"error": str(e)}
            )
    
    def write_text(self, file_path: str, content: str, encoding: str = "utf-8") -> None:
        """
        Write text content to a file.
        
        Args:
            file_path: Path to the file
            content: Text content to write
            encoding: Text encoding (default: utf-8)
            
        Raises:
            FileOperationError: If file cannot be written
        """
        full_path = self.base_path / file_path
        
        # Ensure parent directory exists
        self._ensure_directory_exists(full_path.parent)
        
        try:
            with open(full_path, 'w', encoding=encoding) as f:
                f.write(content)
            logger.debug("Wrote text content to %s", full_path)
        except PermissionError as e:
            logger.error("Permission denied writing to %s: %s", full_path, e)
            raise FilePermissionError(
                file_path=str(full_path),
                operation="write",
                details={"error": str(e)}
            )
        except Exception as e:
            logger.error("Failed to write text file %s: %s", full_path, e)
            raise FileOperationError(
                message=f"Failed to write text file",
                file_path=str(full_path),
                operation="write",
                details={"error": str(e)}
            )
    
    def move_file(self, source_path: str, destination_path: str) -> None:
        """
        Move a file from source to destination.
        
        Args:
            source_path: Source file path
            destination_path: Destination file path
            
        Raises:
            FileNotFoundError: If source file doesn't exist
            FileOperationError: If file cannot be moved
        """
        full_source = self.base_path / source_path
        full_destination = self.base_path / destination_path
        
        if not full_source.exists():
            raise FileNotFoundError(file_path=str(full_source))
        
        # Ensure destination directory exists
        self._ensure_directory_exists(full_destination.parent)
        
        try:
            shutil.move(str(full_source), str(full_destination))
            logger.debug("Moved file from %s to %s", full_source, full_destination)
        except PermissionError as e:
            logger.error("Permission denied moving file: %s", e)
            raise FilePermissionError(
                file_path=str(full_source),
                operation="move",
                details={"destination": str(full_destination), "error": str(e)}
            )
        except Exception as e:
            logger.error("Failed to move file from %s to %s: %s", full_source, full_destination, e)
            raise FileOperationError(
                message=f"Failed to move file",
                file_path=str(full_source),
                operation="move",
                details={"destination": str(full_destination), "error": str(e)}
            )
    
    def delete_file(self, file_path: str) -> None:
        """
        Delete a file.
        
        Args:
            file_path: Path to the file to delete
            
        Raises:
            FileOperationError: If file cannot be deleted
        """
        full_path = self.base_path / file_path
        
        if not full_path.exists():
            logger.debug("File %s doesn't exist, nothing to delete", full_path)
            return
        
        try:
            full_path.unlink()
            logger.debug("Deleted file: %s", full_path)
        except PermissionError as e:
            logger.error("Permission denied deleting %s: %s", full_path, e)
            raise FilePermissionError(
                file_path=str(full_path),
                operation="delete",
                details={"error": str(e)}
            )
        except Exception as e:
            logger.error("Failed to delete file %s: %s", full_path, e)
            raise FileOperationError(
                message=f"Failed to delete file",
                file_path=str(full_path),
                operation="delete",
                details={"error": str(e)}
            )
