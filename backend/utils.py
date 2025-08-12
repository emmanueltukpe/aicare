"""
Pure utility functions for AI CareBot.

This module contains pure utility functions that don't depend on
external services or complex business logic. These are helper
functions that can be used across different parts of the application.
"""

import re
import uuid
from os.path import basename
from typing import List
from logging import getLogger

# Configure logger
logger = getLogger(__name__)


def sanitize_filename(filename: str, extension: str = ".pdf") -> str:
    """
    Sanitize filename to prevent directory traversal and invalid characters.

    This is a pure utility function that doesn't depend on external services.

    Args:
        filename: Original filename
        extension: Expected file extension (default: .pdf)

    Returns:
        str: Sanitized filename
    """
    # Remove path components and keep only the filename
    filename = basename(filename)

    # Remove invalid characters and multiple consecutive underscores in one pass
    filename = re.sub(r'[<>:"/\\|?*]+|_+', '_', filename)

    # Ensure filename is not empty and has correct extension
    if not filename or filename == extension:
        filename = f"document_{uuid.uuid4().hex[:8]}{extension}"
    elif not filename.lower().endswith(extension.lower()):
        filename = f"{filename}{extension}"

    return filename


def generate_unique_id(prefix: str = "", length: int = 8) -> str:
    """
    Generate a unique identifier with optional prefix.

    This is a pure utility function for generating unique IDs.

    Args:
        prefix: Optional prefix for the ID
        length: Length of the random part (default: 8)

    Returns:
        str: Unique identifier
    """
    unique_part = uuid.uuid4().hex[:length]
    return f"{prefix}{unique_part}" if prefix else unique_part


def clean_text(text: str) -> str:
    """
    Clean and normalize text for processing.

    This is a pure utility function that doesn't depend on external services.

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
    text = re.sub(r'\n{3,}', '\n\n', text)

    return text.strip()


def validate_file_extension(filename: str, allowed_extensions: List[str]) -> bool:
    """
    Validate that a filename has an allowed extension.

    Args:
        filename: Filename to validate
        allowed_extensions: List of allowed extensions (e.g., ['.pdf', '.txt'])

    Returns:
        bool: True if filename has an allowed extension
    """
    if not filename:
        return False

    filename_lower = filename.lower()
    return any(filename_lower.endswith(ext.lower()) for ext in allowed_extensions)


def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human-readable format.

    Args:
        size_bytes: File size in bytes

    Returns:
        str: Formatted file size (e.g., "1.5 MB")
    """
    if size_bytes == 0:
        return "0 B"

    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    size = float(size_bytes)

    while size >= 1024.0 and i < len(size_names) - 1:
        size /= 1024.0
        i += 1

    return f"{size:.1f} {size_names[i]}"


def truncate_text(text: str, max_length: int, suffix: str = "...") -> str:
    """
    Truncate text to a maximum length with optional suffix.

    Args:
        text: Text to truncate
        max_length: Maximum length including suffix
        suffix: Suffix to add when truncating (default: "...")

    Returns:
        str: Truncated text
    """
    if not text or len(text) <= max_length:
        return text

    if len(suffix) >= max_length:
        return text[:max_length]

    return text[:max_length - len(suffix)] + suffix


def extract_keywords(text: str, max_keywords: int = 10) -> List[str]:
    """
    Extract simple keywords from text.

    This is a basic keyword extraction that removes common stop words.

    Args:
        text: Text to extract keywords from
        max_keywords: Maximum number of keywords to return

    Returns:
        list: List of keywords
    """
    if not text:
        return []

    # Simple stop words list
    stop_words = {
        'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
        'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have',
        'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should',
        'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we',
        'they', 'me', 'him', 'her', 'us', 'them'
    }

    # Extract words and filter
    words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
    keywords = [word for word in words if word not in stop_words]

    # Count frequency and return most common
    from collections import Counter
    word_counts = Counter(keywords)

    return [word for word, _ in word_counts.most_common(max_keywords)]
