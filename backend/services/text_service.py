"""
Text processing service for AI CareBot.

This module provides business logic for text processing operations,
including chunking, cleaning, and preparation for RAG processing.
"""

from typing import List, Dict, Any, Optional
import logging

from repositories.chunk_repository import ChunkRepository
from models.pdf import PDFProcessingResult
from exceptions.base import ValidationError
from exceptions.file import FileOperationError

logger = logging.getLogger(__name__)


class TextService:
    """
    Service class for text processing operations.
    
    This class provides business logic for text chunking, cleaning,
    and preparation for RAG processing.
    
    Attributes:
        chunk_repository: Repository for chunk storage operations
    """
    
    def __init__(self, chunk_repository: ChunkRepository):
        """
        Initialize the text service.
        
        Args:
            chunk_repository: Repository for chunk storage operations
        """
        self.chunk_repository = chunk_repository
        logger.debug("Initialized text service")
    
    def chunk_text(
        self, 
        text: str, 
        chunk_size: int = 750, 
        overlap: int = 50
    ) -> List[str]:
        """
        Split text into chunks with overlap for RAG processing.
        
        Args:
            text: Input text to chunk
            chunk_size: Maximum number of words per chunk
            overlap: Number of words to overlap between chunks
            
        Returns:
            List[str]: List of text chunks
            
        Raises:
            ValidationError: If parameters are invalid
        """
        if chunk_size <= 0:
            raise ValidationError(
                message="chunk_size must be positive",
                field="chunk_size",
                details={"value": chunk_size}
            )
        
        if overlap < 0:
            raise ValidationError(
                message="overlap cannot be negative",
                field="overlap",
                details={"value": overlap}
            )
        
        if overlap >= chunk_size:
            raise ValidationError(
                message="overlap must be less than chunk_size",
                field="overlap",
                details={"overlap": overlap, "chunk_size": chunk_size}
            )
        
        if not text or not text.strip():
            logger.warning("Empty text provided for chunking")
            return []
        
        logger.info("Chunking text with chunk_size=%d, overlap=%d", chunk_size, overlap)
        
        # Split text into words and convert to list for efficient indexing (optional, but recommended for large texts)
        words = list(text.split())
        total_words = len(words)
        
        logger.info("Total words to chunk: %d", total_words)
        
        if total_words <= chunk_size:
            # Text is smaller than chunk size, return as single chunk
            return [text.strip()]
        
        chunks: List[str] = []
        start_idx = 0
        
        while start_idx < total_words:
            # Calculate end index for current chunk
            end_idx = min(start_idx + chunk_size, total_words)
            
            # Extract chunk words
            chunk_words = words[start_idx:end_idx]
            chunk_text = ' '.join(chunk_words).strip()
            
            if chunk_text:
                chunks.append(chunk_text)
            
            # Move start index forward, accounting for overlap
            if end_idx >= total_words:
                break
            
            start_idx = end_idx - overlap
            
            # Ensure we don't get stuck in an infinite loop
            if start_idx <= 0:
                start_idx = end_idx
        
        logger.info("Created %d chunks from text", len(chunks))
        return chunks
    
    def clean_text(self, text: str) -> str:
        """
        Clean and normalize text for processing.
        
        Args:
            text: Raw text to clean
            
        Returns:
            str: Cleaned text
        """
        if not text:
            return ""
        
        # Remove excessive whitespace
        text = ' '.join(text.split())
        
        # Remove control characters but keep newlines and tabs
        text = ''.join(char for char in text if ord(char) >= 32 or char in '\n\t')
        
        # Normalize line endings
        text = text.replace('\r\n', '\n').replace('\r', '\n')
        
        # Remove excessive newlines (more than 2 consecutive)
        import re
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        logger.debug("Cleaned text: %d characters", len(text))
        return text.strip()
    
    def process_text(
        self,
        text: str,
        chunk_size: int = 750,
        overlap: int = 50,
        clean_text: bool = True
    ) -> PDFProcessingResult:
        """
        Process text by cleaning and chunking.
        
        Args:
            text: Input text to process
            chunk_size: Maximum words per chunk
            overlap: Words to overlap between chunks
            clean_text: Whether to clean the text first
            
        Returns:
            PDFProcessingResult: Processing results with chunks and metadata
            
        Raises:
            ValidationError: If processing parameters are invalid
        """
        import time
        start_time = time.time()
        
        logger.info("Starting text processing")
        
        # Clean text if requested
        if clean_text:
            processed_text = self.clean_text(text)
        else:
            processed_text = text
        
        # Create chunks
        chunks = self.chunk_text(processed_text, chunk_size, overlap)
        
        processing_time = time.time() - start_time
        
        result = PDFProcessingResult(
            extracted_text=processed_text,
            text_length=len(processed_text),
            chunks=chunks,
            num_chunks=len(chunks),
            chunk_size=chunk_size,
            overlap=overlap,
            processing_time=processing_time
        )
        
        logger.info("Text processing completed in %.2fs", processing_time)
        return result
    
    def save_chunks(
        self,
        chunks: List[str],
        filename: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Save text chunks to storage.
        
        Args:
            chunks: List of text chunks
            filename: Base filename for storage
            metadata: Optional metadata to include
            
        Returns:
            str: Path to saved chunks file
            
        Raises:
            FileOperationError: If chunks cannot be saved
        """
        if not chunks:
            raise ValidationError(
                message="Cannot save empty chunks list",
                field="chunks",
                details={"length": 0}
            )
        
        try:
            # Prepare metadata
            chunk_metadata: Dict[str, Any] = {
                "chunk_size_avg": sum(len(chunk.split()) for chunk in chunks) / len(chunks),
                "chunk_size_min": min(len(chunk.split()) for chunk in chunks),
                "chunk_size_max": max(len(chunk.split()) for chunk in chunks),
                **(metadata or {})
            }
            
            saved_path = self.chunk_repository.save_chunks(
                filename=filename,
                chunks=chunks,
                metadata=chunk_metadata
            )
            
            logger.info("Saved %d chunks to %s", len(chunks), saved_path)
            return saved_path
            
        except Exception as e:
            logger.error("Failed to save chunks: %s", e)
            raise FileOperationError(
                message=f"Failed to save text chunks: {e}",
                file_path=filename,
                operation="save_chunks"
            )
    
    def load_chunks(self, filename: str) -> List[str]:
        """
        Load text chunks from storage.
        
        Args:
            filename: Name of the chunks file
            
        Returns:
            List[str]: List of text chunks
            
        Raises:
            FileOperationError: If chunks cannot be loaded
        """
        try:
            chunks = self.chunk_repository.get_chunks_list(filename)
            logger.info("Loaded %d chunks from %s", len(chunks), filename)
            return chunks
        except Exception as e:
            logger.error("Failed to load chunks from %s: %s", filename, e)
            raise FileOperationError(
                message=f"Failed to load text chunks: {e}",
                file_path=filename,
                operation="load_chunks"
            )
    
    def search_chunks(
        self,
        query: str,
        max_results: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search for chunks containing specific text.
        
        Args:
            query: Search query
            max_results: Maximum results to return
            
        Returns:
            List[Dict[str, Any]]: Matching chunks with metadata
        """
        if not query or not query.strip():
            logger.warning("Empty search query provided")
            return []
        
        try:
            results = self.chunk_repository.search_chunks(
                query=query.strip(),
                max_results=max_results
            )
            
            logger.info("Found %d chunks matching query: %s", len(results), query)
            return results
            
        except Exception as e:
            logger.error("Failed to search chunks: %s", e)
            return []
    
    def get_chunk_statistics(self, chunks: List[str]) -> Dict[str, Any]:
        """
        Calculate statistics for a list of chunks.
        
        Args:
            chunks: List of text chunks
            
        Returns:
            Dict[str, Any]: Chunk statistics
        """
        if not chunks:
            return {
                "total_chunks": 0,
                "total_words": 0,
                "total_characters": 0,
                "avg_words_per_chunk": 0,
                "avg_chars_per_chunk": 0,
                "min_words": 0,
                "max_words": 0
            }
        
        word_counts = [len(chunk.split()) for chunk in chunks]
        char_counts = [len(chunk) for chunk in chunks]
        
        stats: Dict[str, Any] = {
            "total_chunks": len(chunks),
            "total_words": sum(word_counts),
            "total_characters": sum(char_counts),
            "avg_words_per_chunk": sum(word_counts) / len(chunks),
            "avg_chars_per_chunk": sum(char_counts) / len(chunks),
            "min_words": min(word_counts),
            "max_words": max(word_counts),
            "min_chars": min(char_counts),
            "max_chars": max(char_counts)
        }
        
        logger.debug("Calculated chunk statistics: %s", stats)
        return stats
    
    def validate_chunks(self, chunks: List[str]) -> Dict[str, Any]:
        """
        Validate a list of text chunks.
        
        Args:
            chunks: List of chunks to validate
            
        Returns:
            Dict[str, Any]: Validation results
        """
        validation_result: Dict[str, Any] = {
            "is_valid": True,
            "issues": [],
            "warnings": [],
            "statistics": self.get_chunk_statistics(chunks)
        }
        
        if not chunks:
            validation_result["is_valid"] = False
            validation_result["issues"].append("No chunks provided")
            return validation_result
        
        # Check for empty chunks
        if any(not chunk.strip() for chunk in chunks):
            empty_chunks = [i for i, chunk in enumerate(chunks) if not chunk.strip()]
            validation_result["warnings"].append(
                f"Found {len(empty_chunks)} empty chunks at indices: {empty_chunks}"
            )
        
        # Check for very short chunks (less than 10 words)
        if any(len(chunk.split()) < 10 for chunk in chunks):
            short_chunks = [i for i, chunk in enumerate(chunks) if len(chunk.split()) < 10]
            validation_result["warnings"].append(
                f"Found {len(short_chunks)} very short chunks (< 10 words)"
            )
        
        # Check for very long chunks (more than 1000 words)
        if any(len(chunk.split()) > 1000 for chunk in chunks):
            long_chunks = [i for i, chunk in enumerate(chunks) if len(chunk.split()) > 1000]
            validation_result["warnings"].append(
                f"Found {len(long_chunks)} very long chunks (> 1000 words)"
            )
        
        logger.debug("Chunk validation completed: %d issues, %d warnings", len(validation_result['issues']), len(validation_result['warnings']))
        return validation_result
