"""
Unit tests for PDF processing functionality.

This module contains comprehensive tests for PDF upload, text extraction,
chunking, and error handling in the AI CareBot application.
"""

import json
import pytest
from unittest.mock import Mock, patch, mock_open, MagicMock
from pathlib import Path
from fastapi.testclient import TestClient
from fastapi import UploadFile
import sys
import os

# Add backend to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../backend'))

from app import app
from utils import (
    extract_text_from_pdf,
    chunk_text,
    save_chunks_to_json,
    sanitize_filename,
    validate_pdf_file,
    PDFProcessingError
)


@pytest.fixture
def client():
    """Create a test client for the FastAPI app."""
    return TestClient(app)


@pytest.fixture
def sample_pdf_content():
    """Sample PDF text content for testing."""
    return """
    This is a sample PDF document for testing purposes.
    It contains multiple paragraphs of text that will be used
    to test the text extraction and chunking functionality.
    
    This is the second paragraph with more content to ensure
    we have enough text for proper chunking tests.
    
    The third paragraph contains even more text to simulate
    a real document with substantial content that needs to be
    processed by the RAG system.
    """


class TestSanitizeFilename:
    """Test filename sanitization functionality."""
    
    def test_sanitize_normal_filename(self):
        """Test sanitizing a normal PDF filename."""
        result = sanitize_filename("document.pdf")
        assert result == "document.pdf"
    
    def test_sanitize_filename_with_invalid_chars(self):
        """Test sanitizing filename with invalid characters."""
        result = sanitize_filename("doc<>ument:test.pdf")
        assert result == "doc_ument_test.pdf"
    
    def test_sanitize_filename_with_path(self):
        """Test sanitizing filename with path components."""
        result = sanitize_filename("../../../malicious.pdf")
        assert result == "malicious.pdf"
    
    def test_sanitize_empty_filename(self):
        """Test sanitizing empty filename."""
        result = sanitize_filename("")
        assert result.endswith(".pdf")
        assert "document_" in result
    
    def test_sanitize_filename_without_extension(self):
        """Test sanitizing filename without PDF extension."""
        result = sanitize_filename("document")
        assert result == "document.pdf"


class TestChunkText:
    """Test text chunking functionality."""
    
    def test_chunk_text_normal(self, sample_pdf_content):
        """Test normal text chunking."""
        chunks = chunk_text(sample_pdf_content, chunk_size=20, overlap=5)
        
        assert len(chunks) > 1
        assert all(isinstance(chunk, str) for chunk in chunks)
        assert all(len(chunk.split()) <= 20 for chunk in chunks)
    
    def test_chunk_text_small_text(self):
        """Test chunking text smaller than chunk size."""
        text = "This is a small text."
        chunks = chunk_text(text, chunk_size=10, overlap=2)
        
        assert len(chunks) == 1
        assert chunks[0] == text.strip()
    
    def test_chunk_text_empty(self):
        """Test chunking empty text."""
        chunks = chunk_text("", chunk_size=10, overlap=2)
        assert chunks == []
    
    def test_chunk_text_invalid_params(self):
        """Test chunking with invalid parameters."""
        with pytest.raises(ValueError):
            chunk_text("test", chunk_size=0, overlap=2)
        
        with pytest.raises(ValueError):
            chunk_text("test", chunk_size=10, overlap=-1)
        
        with pytest.raises(ValueError):
            chunk_text("test", chunk_size=5, overlap=10)
    
    def test_chunk_text_overlap(self):
        """Test that chunks have proper overlap."""
        text = "word1 word2 word3 word4 word5 word6 word7 word8 word9 word10"
        chunks = chunk_text(text, chunk_size=5, overlap=2)
        
        assert len(chunks) > 1
        # Check that there's overlap between consecutive chunks
        for i in range(len(chunks) - 1):
            chunk1_words = chunks[i].split()
            chunk2_words = chunks[i + 1].split()
            # There should be some overlap
            assert len(set(chunk1_words) & set(chunk2_words)) > 0


class TestExtractTextFromPDF:
    """Test PDF text extraction functionality."""
    
    @patch('utils.PdfReader')
    @patch('builtins.open', new_callable=mock_open)
    @patch('pathlib.Path.exists')
    def test_extract_text_success(self, mock_exists, mock_file, mock_pdf_reader):
        """Test successful text extraction from PDF."""
        # Setup mocks
        mock_exists.return_value = True
        mock_page = Mock()
        mock_page.extract_text.return_value = "Sample PDF text content"
        
        mock_reader_instance = Mock()
        mock_reader_instance.is_encrypted = False
        mock_reader_instance.pages = [mock_page]
        mock_pdf_reader.return_value = mock_reader_instance
        
        # Test extraction
        result = extract_text_from_pdf("test.pdf")
        
        assert "Sample PDF text content" in result
        assert "Page 1" in result
    
    @patch('pathlib.Path.exists')
    def test_extract_text_file_not_found(self, mock_exists):
        """Test extraction from non-existent file."""
        mock_exists.return_value = False
        
        with pytest.raises(PDFProcessingError, match="PDF file not found"):
            extract_text_from_pdf("nonexistent.pdf")
    
    def test_extract_text_invalid_extension(self):
        """Test extraction from non-PDF file."""
        with pytest.raises(PDFProcessingError, match="File is not a PDF"):
            extract_text_from_pdf("document.txt")
    
    @patch('utils.PdfReader')
    @patch('builtins.open', new_callable=mock_open)
    @patch('pathlib.Path.exists')
    def test_extract_text_encrypted_pdf(self, mock_exists, mock_file, mock_pdf_reader):
        """Test extraction from encrypted PDF."""
        mock_exists.return_value = True
        
        mock_reader_instance = Mock()
        mock_reader_instance.is_encrypted = True
        mock_pdf_reader.return_value = mock_reader_instance
        
        with pytest.raises(PDFProcessingError, match="Cannot process encrypted PDF"):
            extract_text_from_pdf("encrypted.pdf")
    
    @patch('utils.PdfReader')
    @patch('builtins.open', new_callable=mock_open)
    @patch('pathlib.Path.exists')
    def test_extract_text_no_pages(self, mock_exists, mock_file, mock_pdf_reader):
        """Test extraction from PDF with no pages."""
        mock_exists.return_value = True
        
        mock_reader_instance = Mock()
        mock_reader_instance.is_encrypted = False
        mock_reader_instance.pages = []
        mock_pdf_reader.return_value = mock_reader_instance
        
        with pytest.raises(PDFProcessingError, match="PDF has no pages"):
            extract_text_from_pdf("empty.pdf")


class TestSaveChunksToJSON:
    """Test saving chunks to JSON functionality."""
    
    @patch('builtins.open', new_callable=mock_open)
    @patch('pathlib.Path.mkdir')
    def test_save_chunks_success(self, mock_mkdir, mock_file):
        """Test successful saving of chunks to JSON."""
        chunks = ["chunk1", "chunk2", "chunk3"]
        
        result = save_chunks_to_json(chunks, "test_document", "/tmp/chunks")
        
        assert result.endswith("test_document.json")
        mock_file.assert_called_once()
        mock_mkdir.assert_called_once()
    
    def test_save_chunks_empty_list(self):
        """Test saving empty chunks list."""
        with pytest.raises(ValueError, match="Cannot save empty chunks list"):
            save_chunks_to_json([], "test")
    
    def test_save_chunks_empty_filename(self):
        """Test saving with empty filename."""
        with pytest.raises(ValueError, match="Filename cannot be empty"):
            save_chunks_to_json(["chunk1"], "")
    
    @patch('builtins.open', side_effect=IOError("Permission denied"))
    @patch('pathlib.Path.mkdir')
    def test_save_chunks_io_error(self, mock_mkdir, mock_file):
        """Test handling of I/O errors during save."""
        chunks = ["chunk1", "chunk2"]
        
        with pytest.raises(IOError, match="Failed to save chunks"):
            save_chunks_to_json(chunks, "test", "/tmp/chunks")


class TestValidatePDFFile:
    """Test PDF file validation functionality."""
    
    @patch('utils.PdfReader')
    @patch('builtins.open', new_callable=mock_open)
    @patch('pathlib.Path.exists')
    @patch('pathlib.Path.stat')
    def test_validate_pdf_success(self, mock_stat, mock_exists, mock_file, mock_pdf_reader):
        """Test successful PDF validation."""
        # Setup mocks
        mock_exists.return_value = True
        mock_stat.return_value.st_size = 1024
        
        mock_page = Mock()
        mock_page.extract_text.return_value = "Sample text"
        
        mock_reader_instance = Mock()
        mock_reader_instance.is_encrypted = False
        mock_reader_instance.pages = [mock_page]
        mock_pdf_reader.return_value = mock_reader_instance
        
        result = validate_pdf_file("test.pdf")
        
        assert result["is_valid"] is True
        assert result["file_exists"] is True
        assert result["file_size"] == 1024
        assert result["num_pages"] == 1
        assert result["has_text"] is True
    
    @patch('pathlib.Path.exists')
    def test_validate_pdf_not_exists(self, mock_exists):
        """Test validation of non-existent file."""
        mock_exists.return_value = False
        
        result = validate_pdf_file("nonexistent.pdf")
        
        assert result["is_valid"] is False
        assert result["file_exists"] is False
        assert "File does not exist" in result["error_message"]


class TestPDFUploadEndpoint:
    """Test the /upload-pdf endpoint."""
    
    def test_upload_pdf_no_file(self, client):
        """Test upload endpoint without file."""
        response = client.post("/upload-pdf")
        assert response.status_code == 422  # Missing required file
    
    def test_upload_pdf_invalid_extension(self, client):
        """Test upload with non-PDF file."""
        fake_file = ("test.txt", b"This is not a PDF", "text/plain")
        
        response = client.post("/upload-pdf", files={"file": fake_file})
        assert response.status_code == 400
        
        data = response.json()
        assert "Only PDF files are supported" in data["detail"]
    
    def test_upload_pdf_invalid_mime_type(self, client):
        """Test upload with invalid MIME type."""
        fake_file = ("test.pdf", b"fake pdf content", "text/plain")
        
        response = client.post("/upload-pdf", files={"file": fake_file})
        assert response.status_code == 400
        
        data = response.json()
        assert "Invalid file type" in data["detail"]
    
    def test_upload_pdf_empty_file(self, client):
        """Test upload with empty file."""
        empty_file = ("test.pdf", b"", "application/pdf")
        
        response = client.post("/upload-pdf", files={"file": empty_file})
        assert response.status_code == 400
        
        data = response.json()
        assert "File is empty" in data["detail"]
    
    @patch('app.validate_pdf_file')
    @patch('app.extract_text_from_pdf')
    @patch('app.chunk_text')
    @patch('app.save_chunks_to_json')
    @patch('app.shutil.move')
    def test_upload_pdf_success(self, mock_move, mock_save_chunks, mock_chunk, 
                               mock_extract, mock_validate, client):
        """Test successful PDF upload and processing."""
        # Setup mocks
        mock_validate.return_value = {
            "is_valid": True,
            "num_pages": 2,
            "has_text": True
        }
        mock_extract.return_value = "Sample extracted text from PDF"
        mock_chunk.return_value = ["chunk1", "chunk2"]
        mock_save_chunks.return_value = "/path/to/chunks.json"
        
        # Create fake PDF file
        pdf_content = b"fake pdf content for testing"
        fake_file = ("test_document.pdf", pdf_content, "application/pdf")
        
        response = client.post("/upload-pdf", files={"file": fake_file})
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["status"] == "success"
        assert data["filename"] == "test_document.pdf"
        assert data["sanitized_filename"] == "test_document.pdf"
        assert data["file_size"] == len(pdf_content)
        assert data["num_pages"] == 2
        assert data["num_chunks"] == 2
        assert "chunks_file" in data
        assert "timestamp" in data
