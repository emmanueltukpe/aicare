"""
Unit tests for the refactored AI CareBot application.

This module contains tests for the new layered architecture,
including services, controllers, and API endpoints.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from fastapi.testclient import TestClient
import sys
import os

# Add backend to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../backend'))

from app_new import app
from services.pdf_service import PDFService
from services.text_service import TextService
from services.query_service import QueryService
from repositories.pdf_repository import PDFRepository
from repositories.chunk_repository import ChunkRepository
from models.pdf import PDFValidationResult
from utils import sanitize_filename, clean_text, generate_unique_id


@pytest.fixture
def client():
    """Create a test client for the refactored FastAPI app."""
    return TestClient(app)


class TestUtils:
    """Test pure utility functions."""
    
    def test_sanitize_filename_normal(self):
        """Test sanitizing a normal filename."""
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
    
    def test_clean_text(self):
        """Test text cleaning functionality."""
        dirty_text = "  This   is\n\n\n  dirty   text  \r\n  "
        clean = clean_text(dirty_text)
        assert clean == "This is\n\n dirty text"
    
    def test_generate_unique_id(self):
        """Test unique ID generation."""
        id1 = generate_unique_id("test_", 8)
        id2 = generate_unique_id("test_", 8)
        
        assert id1.startswith("test_")
        assert id2.startswith("test_")
        assert id1 != id2
        assert len(id1) == 13  # "test_" + 8 chars


class TestPDFService:
    """Test PDF service functionality."""
    
    @pytest.fixture
    def pdf_repository(self):
        """Mock PDF repository."""
        return Mock(spec=PDFRepository)
    
    @pytest.fixture
    def pdf_service(self, pdf_repository):
        """Create PDF service with mocked repository."""
        return PDFService(pdf_repository)
    
    def test_sanitize_filename(self, pdf_service):
        """Test filename sanitization in service."""
        result = pdf_service.sanitize_filename("test document.pdf")
        assert result == "test document.pdf"
    
    @patch('services.pdf_service.Path')
    @patch('services.pdf_service.PdfReader')
    def test_validate_pdf_file(self, mock_pdf_reader, mock_path, pdf_service):
        """Test PDF file validation."""
        # Setup mocks
        mock_path_instance = Mock()
        mock_path_instance.exists.return_value = True
        mock_path_instance.stat.return_value.st_size = 1024
        mock_path.return_value = mock_path_instance
        
        mock_reader = Mock()
        mock_reader.is_encrypted = False
        mock_reader.pages = [Mock(), Mock()]  # 2 pages
        mock_pdf_reader.return_value = mock_reader
        
        # Mock page text extraction
        mock_reader.pages[0].extract_text.return_value = "Sample text"
        
        with patch('builtins.open', mock_open()):
            result = pdf_service.validate_pdf_file("test.pdf")
        
        assert isinstance(result, PDFValidationResult)
        assert result.is_valid is True
        assert result.num_pages == 2


class TestTextService:
    """Test text service functionality."""
    
    @pytest.fixture
    def chunk_repository(self):
        """Mock chunk repository."""
        return Mock(spec=ChunkRepository)
    
    @pytest.fixture
    def text_service(self, chunk_repository):
        """Create text service with mocked repository."""
        return TextService(chunk_repository)
    
    def test_chunk_text_normal(self, text_service):
        """Test normal text chunking."""
        text = "This is a test text with multiple words for chunking purposes."
        chunks = text_service.chunk_text(text, chunk_size=5, overlap=2)
        
        assert len(chunks) > 1
        assert all(isinstance(chunk, str) for chunk in chunks)
    
    def test_chunk_text_small_text(self, text_service):
        """Test chunking text smaller than chunk size."""
        text = "Small text."
        chunks = text_service.chunk_text(text, chunk_size=10, overlap=2)
        
        assert len(chunks) == 1
        assert chunks[0] == text.strip()
    
    def test_chunk_text_invalid_params(self, text_service):
        """Test chunking with invalid parameters."""
        from exceptions.base import ValidationError
        
        with pytest.raises(ValidationError):
            text_service.chunk_text("test", chunk_size=0, overlap=2)


class TestQueryService:
    """Test query service functionality."""
    
    @pytest.fixture
    def chunk_repository(self):
        """Mock chunk repository."""
        return Mock(spec=ChunkRepository)
    
    @pytest.fixture
    def query_service(self, chunk_repository):
        """Create query service with mocked repository."""
        return QueryService(chunk_repository)
    
    def test_validate_query_valid(self, query_service):
        """Test valid query validation."""
        # Should not raise exception
        query_service.validate_query("How can I reset my password?")
    
    def test_validate_query_empty(self, query_service):
        """Test empty query validation."""
        from exceptions.base import ValidationError
        
        with pytest.raises(ValidationError):
            query_service.validate_query("")
    
    def test_validate_query_too_long(self, query_service):
        """Test overly long query validation."""
        from exceptions.base import ValidationError
        
        long_query = "a" * 600
        with pytest.raises(ValidationError):
            query_service.validate_query(long_query, max_length=500)
    
    def test_search_relevant_chunks(self, query_service, chunk_repository):
        """Test searching for relevant chunks."""
        # Mock repository response
        chunk_repository.search_chunks.return_value = [
            {"text": "Sample chunk", "source": "test.pdf"}
        ]
        
        result = query_service.search_relevant_chunks("test query")
        
        assert len(result) == 1
        assert result[0]["text"] == "Sample chunk"
        chunk_repository.search_chunks.assert_called_once()


class TestHealthEndpoints:
    """Test health check endpoints."""
    
    def test_root_endpoint(self, client):
        """Test the root endpoint returns welcome message."""
        response = client.get("/")
        assert response.status_code == 200
        
        data = response.json()
        assert "message" in data
        assert "AI CareBot" in data["message"]
        assert "version" in data
        assert "endpoints" in data
    
    def test_health_endpoint(self, client):
        """Test the health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data
        assert "version" in data
        assert "uptime" in data


class TestPDFEndpoints:
    """Test PDF processing endpoints."""
    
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
    
    def test_list_pdfs(self, client):
        """Test listing PDF files."""
        with patch('repositories.pdf_repository.PDFRepository.list_pdfs') as mock_list:
            mock_list.return_value = ["test1.pdf", "test2.pdf"]
            
            with patch('repositories.pdf_repository.PDFRepository.get_storage_stats') as mock_stats:
                mock_stats.return_value = {"total_files": 2, "total_size_bytes": 2048}
                
                response = client.get("/pdfs")
                assert response.status_code == 200
                
                data = response.json()
                assert "files" in data
                assert "count" in data
                assert data["count"] == 2


class TestQueryEndpoints:
    """Test query processing endpoints."""
    
    def test_query_endpoint_valid_request(self, client):
        """Test query endpoint with valid request."""
        query_data = {
            "query": "How can I reset my password?",
            "context": {"user_id": "test_user"}
        }
        
        with patch('services.query_service.QueryService.process_query') as mock_process:
            from models.query import QueryResponse
            from datetime import datetime
            
            mock_process.return_value = QueryResponse(
                response="Test response",
                confidence=0.8,
                sources=["test.pdf"],
                timestamp=datetime.now()
            )
            
            response = client.post("/query", json=query_data)
            assert response.status_code == 200
            
            data = response.json()
            assert "response" in data
            assert "confidence" in data
            assert "sources" in data
    
    def test_search_knowledge_base(self, client):
        """Test knowledge base search endpoint."""
        with patch('controllers.query_controller.QueryController.search_knowledge_base') as mock_search:
            mock_search.return_value = {
                "query": "test",
                "results": [],
                "count": 0
            }
            
            response = client.get("/search?q=test")
            assert response.status_code == 200
            
            data = response.json()
            assert "query" in data
            assert "results" in data
            assert "count" in data


def mock_open(mock=None, read_data=''):
    """Helper function to create mock open context manager."""
    if mock is None:
        mock = MagicMock()
    
    handle = MagicMock()
    handle.read.return_value = read_data
    handle.__enter__.return_value = handle
    mock.return_value = handle
    return mock
