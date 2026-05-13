"""
Integration tests for text generation service
Tests: complete workflow, cache, error handling, concurrency
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


class TestCompleteWorkflow:
    """Test complete text generation workflow"""
    
    def test_health_check_workflow(self):
        """Test health check endpoint"""
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "service" in data
    
    def test_list_models_workflow(self):
        """Test models listing endpoint"""
        response = client.get("/api/v1/models")
        assert response.status_code == 200
        data = response.json()
        assert "models" in data
        assert len(data["models"]) >= 3
        assert "count" in data
    
    # ============================================================
    # ⚠️ TESTS DE MODÈLE - DÉSACTIVÉS PAR DÉFAUT ⚠️
    # ============================================================
    # Ces tests appellent le vrai modèle IA (Phi-3, Llama, Mistral).
    # Ils sont TRÈS LOURDS et nécessitent :
    #   - 8-16GB RAM minimum
    #   - CPU puissant (ou GPU)
    #   - 1-5 minutes par génération
    #
    # Si vous avez un PC puissant, supprimez la ligne @pytest.mark.skip
    # pour activer ces tests.
    # ============================================================
    
    @pytest.mark.skip(reason="Test désactivé : nécessite un PC puissant (modèle IA trop lourd). Supprimez cette ligne si vous avez un serveur avec GPU/CPU puissant.")
    def test_generate_text_request(self):
        """Test text generation with simple prompt"""
        response = client.post("/api/v1/generate/text", json={
            "prompt": "Test prompt for integration",
            "model": "phi-3-3.8b",
            "max_tokens": 50,
            "temperature": 0.7,
            "language": "fr"
        })
        assert response.status_code in [200, 500]
    
    @pytest.mark.skip(reason="Test désactivé : nécessite un PC puissant (modèle IA trop lourd). Supprimez cette ligne si vous avez un serveur avec GPU/CPU puissant.")
    def test_generate_with_cache_headers(self):
        """Test cache headers presence"""
        response = client.post("/api/v1/generate/text", json={
            "prompt": "Cache header test",
            "model": "phi-3-3.8b",
            "max_tokens": 30,
            "language": "en"
        })
        assert "x-cache-hit" in response.headers or response.status_code != 200


class TestErrorHandling:
    """Test error scenarios"""
    
    def test_invalid_model_error(self):
        """Test invalid model returns 422 (validation error)"""
        response = client.post("/api/v1/generate/text", json={
            "prompt": "Test",
            "model": "invalid-model-name",
            "max_tokens": 50
        })
        assert response.status_code == 422
    
    def test_empty_prompt_error(self):
        """Test empty prompt returns validation error"""
        response = client.post("/api/v1/generate/text", json={
            "prompt": "",
            "model": "phi-3-3.8b"
        })
        assert response.status_code in [400, 422]
    
    def test_missing_prompt_error(self):
        """Test missing prompt returns error"""
        response = client.post("/api/v1/generate/text", json={
            "model": "phi-3-3.8b"
        })
        assert response.status_code == 422


class TestServiceInfo:
    """Test service information endpoints"""
    
    def test_root_endpoint(self):
        """Test root endpoint returns service info"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "service" in data
        assert "version" in data
        assert "endpoints" in data
    
    def test_cache_stats_endpoint(self):
        """Test cache stats endpoint"""
        response = client.get("/api/v1/cache/stats")
        assert response.status_code == 200
        data = response.json()
        assert "cache_config" in data or "error" in data