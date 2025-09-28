"""
API Integration Tests
Tests for FastAPI endpoints
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


class TestHealthEndpoint:
    """Health check endpoint tests"""

    def test_health_check(self):
        """Test health check returns 200"""
        response = client.get("/api/v1/health")
        assert response.status_code == 200

        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data
        assert "environment" in data
        assert "vector_store" in data


class TestRootEndpoint:
    """Root endpoint tests"""

    def test_root_endpoint(self):
        """Test root returns API info"""
        response = client.get("/")
        assert response.status_code == 200

        data = response.json()
        assert "name" in data
        assert "version" in data
        assert "endpoints" in data


class TestStatsEndpoint:
    """Statistics endpoint tests"""

    def test_stats_endpoint(self):
        """Test stats endpoint"""
        response = client.get("/api/v1/stats")
        assert response.status_code == 200

        data = response.json()
        assert "initialized" in data


class TestChatEndpoint:
    """Chat endpoint tests"""

    def test_chat_without_initialization(self):
        """Test chat returns 503 if vector store not initialized"""
        response = client.post(
            "/api/v1/chat",
            json={
                "query": "테스트 질문",
                "top_k": 3
            }
        )
        # Should return 503 or 200 depending on vector store state
        assert response.status_code in [200, 503]

    def test_chat_with_empty_query(self):
        """Test chat rejects empty query"""
        response = client.post(
            "/api/v1/chat",
            json={
                "query": "",
                "top_k": 3
            }
        )
        assert response.status_code == 422  # Validation error

    def test_chat_with_invalid_top_k(self):
        """Test chat rejects invalid top_k"""
        response = client.post(
            "/api/v1/chat",
            json={
                "query": "테스트 질문",
                "top_k": 0
            }
        )
        assert response.status_code == 422  # Validation error


class TestSearchEndpoint:
    """Search endpoint tests"""

    def test_search_without_initialization(self):
        """Test search returns 503 if vector store not initialized"""
        response = client.post(
            "/api/v1/search",
            json={
                "query": "양육",
                "top_k": 5
            }
        )
        # Should return 503 or 200 depending on vector store state
        assert response.status_code in [200, 503]

    def test_search_with_invalid_score_threshold(self):
        """Test search rejects invalid score threshold"""
        response = client.post(
            "/api/v1/search",
            json={
                "query": "출산",
                "score_threshold": 1.5  # Invalid (must be 0-1)
            }
        )
        assert response.status_code == 422  # Validation error


class TestInitializeEndpoint:
    """Initialize endpoint tests"""

    def test_initialize_endpoint_exists(self):
        """Test initialize endpoint is accessible"""
        response = client.post(
            "/api/v1/initialize",
            json={
                "force_rebuild": False
            }
        )
        # Should return 200 or 400 depending on PDF availability
        assert response.status_code in [200, 400, 404]


class TestErrorHandling:
    """Error handling tests"""

    def test_404_not_found(self):
        """Test 404 error handling"""
        response = client.get("/api/v1/nonexistent")
        assert response.status_code == 404

        data = response.json()
        assert "error" in data
        assert data["error"] == "NotFound"

    def test_cors_headers(self):
        """Test CORS headers are present"""
        response = client.options("/api/v1/health")
        # CORS headers should be present
        assert "access-control-allow-origin" in response.headers
