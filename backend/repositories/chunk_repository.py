"""
Chunk repository for AI CareBot.

This module provides the data access layer for text chunk operations,
including storage, retrieval, and management of processed text chunks.
"""

import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
import logging

from .file_repository import FileRepository
from exceptions.file import FileNotFoundError, FileOperationError

logger = logging.getLogger(__name__)


class ChunkRepository(FileRepository):
    """
    Repository class for text chunk operations.

    This class extends FileRepository to provide chunk-specific
    storage and retrieval operations for processed text data.

    Attributes:
        chunks_directory: Directory for storing chunk files
    """

    def __init__(self, chunks_directory: str):
        """
        Initialize the chunk repository.

        Args:
            chunks_directory: Directory path for chunk storage
        """
        super().__init__(chunks_directory)
        self.chunks_directory = Path(chunks_directory)
        logger.debug(
            "Initialized chunk repository with directory: %s", chunks_directory)

    def save_chunks(
        self,
        filename: str,
        chunks: List[str],
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Save text chunks to a JSON file.

        Args:
            filename: Base filename (without extension)
            chunks: List of text chunks to save
            metadata: Optional metadata to include

        Returns:
            str: Full path to the saved chunks file

        Raises:
            FileOperationError: If chunks cannot be saved
        """
        if not chunks:
            raise FileOperationError(
                message="Cannot save empty chunks list",
                operation="save_chunks",
                details={"filename": filename}
            )

        # Ensure filename has .json extension
        if not filename.lower().endswith('.json'):
            filename = f"{filename}.json"

        # Prepare chunks data structure
        chunks_data: Dict[str, Any] = {
            "metadata": {
                "total_chunks": len(chunks),
                "created_at": datetime.now(timezone.utc).isoformat(),
                "source_filename": filename.replace('_chunks.json', '.pdf'),
                **(metadata or {})
            },
            "chunks": [
                {
                    "chunk_id": i,
                    "text": chunk,
                    "word_count": len(chunk.split()),
                    "char_count": len(chunk)
                }
                for i, chunk in enumerate(chunks)
            ]
        }

        try:
            json_content: str = json.dumps(
                chunks_data, indent=2, ensure_ascii=False)
            self.write_text(filename, json_content)

            full_path = self.base_path / filename
            logger.info("Saved %d chunks to: %s", len(chunks), full_path)
            return str(full_path)

        except Exception as e:
            logger.error("Failed to save chunks to %s: %s", filename, e)
            raise FileOperationError(
                message=f"Failed to save chunks",
                file_path=filename,
                operation="save_chunks",
                details={"error": str(e), "num_chunks": len(chunks)}
            )

    def load_chunks(self, filename: str) -> Dict[str, Any]:
        """
        Load text chunks from a JSON file.

        Args:
            filename: Name of the chunks file

        Returns:
            Dict[str, Any]: Loaded chunks data with metadata

        Raises:
            FileNotFoundError: If chunks file doesn't exist
            FileOperationError: If chunks cannot be loaded
        """
        if not filename.lower().endswith('.json'):
            filename = f"{filename}.json"

        if not self.exists(filename):
            raise FileNotFoundError(
                message=f"Chunks file not found: {filename}",
                file_path=str(self.base_path / filename)
            )

        try:
            full_path = self.base_path / filename
            with open(full_path, 'r', encoding='utf-8') as f:
                chunks_data: Dict[str, Any] = json.load(f)

            logger.debug("Loaded chunks from: %s", full_path)
            return chunks_data

        except json.JSONDecodeError as e:
            logger.error("Invalid JSON in chunks file %s: %s", filename, e)
            raise FileOperationError(
                message=f"Invalid JSON format in chunks file",
                file_path=filename,
                operation="load_chunks",
                details={"error": str(e)}
            )
        except Exception as e:
            logger.error("Failed to load chunks from %s: %s", filename, e)
            raise FileOperationError(
                message=f"Failed to load chunks",
                file_path=filename,
                operation="load_chunks",
                details={"error": str(e)}
            )

    def get_chunks_list(self, filename: str) -> List[str]:
        """
        Get just the list of text chunks from a file.

        Args:
            filename: Name of the chunks file

        Returns:
            List[str]: List of text chunks

        Raises:
            FileNotFoundError: If chunks file doesn't exist
            FileOperationError: If chunks cannot be loaded
        """
        chunks_data: Dict[str, Any] = self.load_chunks(filename)

        try:
            chunks = [chunk_info["text"]
                      for chunk_info in chunks_data["chunks"]]
            logger.debug("Extracted %d chunks from %s", len(chunks), filename)
            return chunks
        except KeyError as e:
            logger.error(
                "Invalid chunks file format in %s: missing %s", filename, e)
            raise FileOperationError(
                message=f"Invalid chunks file format",
                file_path=filename,
                operation="get_chunks_list",
                details={"missing_key": str(e)}
            )

    def list_chunk_files(self) -> List[str]:
        """
        List all chunk files in the repository.

        Returns:
            List[str]: List of chunk filenames
        """
        try:
            chunk_files = [
                f.name for f in self.base_path.iterdir()
                if f.is_file() and f.suffix.lower() == '.json'
            ]
            logger.debug("Found %d chunk files", len(chunk_files))
            return sorted(chunk_files)
        except Exception as e:
            logger.error("Failed to list chunk files: %s", e)
            return []

    def get_chunk_metadata(self, filename: str) -> Dict[str, Any]:
        """
        Get metadata for a chunks file.

        Args:
            filename: Name of the chunks file

        Returns:
            Dict[str, Any]: Chunk file metadata

        Raises:
            FileNotFoundError: If chunks file doesn't exist
            FileOperationError: If metadata cannot be retrieved
        """
        chunks_data: Dict[str, Any] = self.load_chunks(filename)

        try:
            metadata: Dict[str, Any] = chunks_data.get("metadata", {})

            # Add file system metadata
            file_metadata: int = super().get_file_size(filename)
            metadata.update({
                "filename": filename,
                "file_path": str(self.base_path / filename),
                "file_size": file_metadata
            })

            logger.debug("Retrieved metadata for %s", filename)
            return metadata

        except Exception as e:
            logger.error(
                "Failed to get chunk metadata for %s: %s", filename, e)
            raise FileOperationError(
                message=f"Failed to get chunk metadata",
                file_path=filename,
                operation="get_metadata",
                details={"error": str(e)}
            )

    def delete_chunks(self, filename: str) -> None:
        """
        Delete a chunks file from the repository.

        Args:
            filename: Name of the chunks file to delete

        Raises:
            FileOperationError: If chunks file cannot be deleted
        """
        if not filename.lower().endswith('.json'):
            filename = f"{filename}.json"

        self.delete_file(filename)
        logger.info("Deleted chunks file: %s", filename)

    def search_chunks(self, query: str, max_results: int = 10) -> List[Dict[str, Any]]:
        """
        Search for chunks containing specific text.

        Args:
            query: Search query text
            max_results: Maximum number of results to return

        Returns:
            List[Dict[str, Any]]: List of matching chunks with metadata
        """
        results: List[Dict[str, Any]] = []
        query_lower: str = query.lower()

        try:
            chunk_files = self.list_chunk_files()

            for filename in chunk_files:
                if len(results) >= max_results:
                    break

                try:
                    chunks_data = self.load_chunks(filename)
                    source_filename = chunks_data["metadata"].get(
                        "source_filename", "unknown")

                    for chunk_info in chunks_data["chunks"]:
                        if len(results) >= max_results:
                            break

                        if query_lower in chunk_info["text"].lower():
                            results.append({
                                "filename": filename,
                                "chunk_id": chunk_info["chunk_id"],
                                "text": chunk_info["text"],
                                "word_count": chunk_info["word_count"],
                                "source": source_filename
                            })

                except Exception as e:
                    logger.warning("Failed to search in file: %s",
                                   filename, exc_info=e)
                    continue

            logger.debug("Found %d chunks matching query", len(results))
            return results

        except Exception as e:
            logger.error("Failed to search chunks: %s", e)
            return []

    def get_storage_stats(self) -> Dict[str, Any]:
        """
        Get storage statistics for the chunk repository.

        Returns:
            Dict[str, Any]: Storage statistics
        """
        try:
            chunk_files = self.list_chunk_files()
            total_size: int = 0
            total_chunks: int = 0

            for filename in chunk_files:
                try:
                    total_size += self.get_file_size(filename)
                    metadata = self.get_chunk_metadata(filename)
                    total_chunks += metadata.get("total_chunks", 0)
                except Exception as e:
                    logger.warning(
                        "Failed to get stats for %s: %s", filename, e)

            stats: Dict[str, Any] = {
                "total_files": len(chunk_files),
                "total_chunks": total_chunks,
                "total_size_bytes": total_size,
                "total_size_mb": round(total_size / (1024 * 1024), 2),
                "directory": str(self.base_path)
            }

            logger.debug("Chunk storage stats: %s", stats)
            return stats

        except Exception as e:
            logger.error("Failed to get chunk storage stats: %s", e)
            return {
                "total_files": 0,
                "total_chunks": 0,
                "total_size_bytes": 0,
                "total_size_mb": 0.0,
                "directory": str(self.base_path),
                "error": str(e)
            }
