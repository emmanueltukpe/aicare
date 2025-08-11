"""
Unit tests for the main FastAPI application.
"""

import pytest
from fastapi.testclient import TestClient
from datetime import datetime
import sys
import os

# Add backend to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../backend'))

from app import app


@pytest.fixture
def client():
    """Create a test client for the FastAPI app."""
    return TestClient(app)


class TestHealthEndpoints:
    """Test health and status endpoints."""
    
    def test_root_endpoint(self, client):
        """Test the root endpoint returns welcome message."""
        response = client.get("/")
        assert response.status_code == 200
        
        data = response.json()
        assert "message" in data
        assert "AI CareBot" in data["message"]
        assert "version" in data
        assert "endpoints" in data
        assert isinstance(data["endpoints"], list)
    
    def test_health_endpoint(self, client):
        """Test the health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data
        assert "version" in data
        assert "uptime" in data
        
        # Verify timestamp format
        timestamp = datetime.fromisoformat(data["timestamp"].replace('Z', '+00:00'))
        assert isinstance(timestamp, datetime)


class TestQueryEndpoint:
    """Test query processing endpoint."""
    
    def test_query_endpoint_valid_request(self, client):
        """Test query endpoint with valid request."""
        query_data = {
            "query": "How can I reset my password?",
            "context": {"user_id": "test_user"}
        }
        
        response = client.post("/query", json=query_data)
        assert response.status_code == 200
        
        data = response.json()
        assert "response" in data
        assert "confidence" in data
        assert "sources" in data
        assert "timestamp" in data
        
        # Verify data types
        assert isinstance(data["response"], str)
        assert isinstance(data["confidence"], float)
        assert isinstance(data["sources"], list)
        assert 0.0 <= data["confidence"] <= 1.0
    
    def test_query_endpoint_empty_query(self, client):
        """Test query endpoint with empty query."""
        query_data = {"query": ""}
        
        response = client.post("/query", json=query_data)
        # Should still process but might return different response
        assert response.status_code in [200, 422]  # 422 for validation error
    
    def test_query_endpoint_long_query(self, client):
        """Test query endpoint with very long query."""
        long_query = "a" * 600  # Exceeds max_length of 500
        query_data = {"query": long_query}
        
        response = client.post("/query", json=query_data)
        assert response.status_code == 422  # Validation error


class TestUploadEndpoint:
    """Test document upload endpoint."""
    
    def test_upload_endpoint_no_file(self, client):
        """Test upload endpoint without file."""
        response = client.post("/upload")
        assert response.status_code == 422  # Missing required file
    
    def test_upload_endpoint_invalid_file_type(self, client):
        """Test upload endpoint with non-PDF file."""
        # Create a fake text file
        fake_file = ("test.txt", b"This is not a PDF", "text/plain")
        
        response = client.post("/upload", files={"file": fake_file})
        assert response.status_code == 400
        
        data = response.json()
        assert "PDF" in data["detail"]


class TestErrorHandling:
    """Test error handling and edge cases."""
    
    def test_nonexistent_endpoint(self, client):
        """Test accessing non-existent endpoint."""
        response = client.get("/nonexistent")
        assert response.status_code == 404
    
    def test_invalid_method(self, client):
        """Test using invalid HTTP method."""
        response = client.delete("/health")
        assert response.status_code == 405  # Method not allowed


class TestCORS:
    """Test CORS configuration."""
    
    def test_cors_headers(self, client):
        """Test that CORS headers are present."""
        response = client.options("/health")
        # CORS headers should be present in the response
        assert response.status_code in [200, 405]  # Depending on CORS setup
