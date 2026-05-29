"""Test health, status, and root endpoints."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


class TestHealthAndStatus:
    """Test basic server health and status endpoints."""

    def test_health_returns_ok(self, client):
        """GET /health should return status ok."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "pollinations.ai" in data.get("providers", [])

    def test_api_status(self, client):
        """GET /api/v1/status should return provider status."""
        response = client.get("/api/v1/status")
        assert response.status_code == 200
        data = response.json()
        # Should confirm at least one provider is available
        assert isinstance(data, dict)

    def test_dashboard_returns_html(self, client):
        """GET / should return HTML dashboard."""
        response = client.get("/")
        assert response.status_code == 200
        assert "text/html" in response.headers.get("content-type", "")

    def test_swagger_docs(self, client):
        """GET /docs should return Swagger UI."""
        response = client.get("/docs")
        assert response.status_code == 200
        assert "text/html" in response.headers.get("content-type", "")
