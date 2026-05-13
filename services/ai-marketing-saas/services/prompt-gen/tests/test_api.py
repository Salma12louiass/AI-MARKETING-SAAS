"""
Tests pour les endpoints API
"""

import pytest
from httpx import AsyncClient
from unittest.mock import Mock, AsyncMock, patch

from app.main import app


class TestHealthEndpoint:
    """Tests pour le endpoint health"""

    @pytest.mark.asyncio
    async def test_health_check(self):
        """Test le health check"""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/api/v1/health")

            assert response.status_code == 200
            data = response.json()
            assert "status" in data
            assert "service" in data


class TestOptimizeEndpoint:
    """Tests pour le endpoint d'optimisation"""

    @pytest.mark.asyncio
    async def test_optimize_prompt_success(self):
        """Test l'optimisation réussie d'un prompt"""
        payload = {
            "original_prompt": "Create a marketing post",
            "content_type": "social_media",
            "target_audience": "young professionals",
            "goal": "increase_engagement",
            "language": "en",
            "optimization_level": "standard"
        }

        with patch('app.api.v1.endpoints.get_service') as mock_get_service:
            mock_service = AsyncMock()
            mock_service.optimize_prompt = AsyncMock(
                return_value=Mock(
                    original_prompt="Create a marketing post",
                    optimized_prompt="Create an engaging Instagram post...",
                    improvements=["Added specificity", "Added target audience details"],
                    score=8.5,
                    reasoning="Better structured prompt",
                    confidence=0.87,
                    optimization_time_ms=1250,
                    suggestions=["Test with different audiences"],
                    metadata={}
                )
            )
            mock_get_service.return_value = mock_service

            async with AsyncClient(app=app, base_url="http://test") as client:
                response = await client.post("/api/v1/optimize", json=payload)

                assert response.status_code == 200
                data = response.json()
                assert data["original_prompt"] == "Create a marketing post"
                assert data["score"] == 8.5

    @pytest.mark.asyncio
    async def test_optimize_prompt_invalid_content_type(self):
        """Test avec un content_type invalide"""
        payload = {
            "original_prompt": "Create content",
            "content_type": "invalid_type",
            "target_audience": "test",
            "goal": "test",
            "language": "en",
            "optimization_level": "standard"
        }

        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post("/api/v1/optimize", json=payload)

            assert response.status_code == 422  # Validation error


class TestTemplateGenerationEndpoint:
    """Tests pour le endpoint de génération depuis template"""

    @pytest.mark.asyncio
    async def test_generate_from_template_success(self):
        """Test la génération réussie depuis un template"""
        payload = {
            "template_id": "social_media_instagram_carousel",
            "parameters": {
                "product": "Fitness App",
                "target_audience": "fitness enthusiasts",
                "brand_name": "FitLife",
                "tone": "excited"
            },
            "language": "en",
            "optimization_level": "standard"
        }

        with patch('app.api.v1.endpoints.get_service') as mock_get_service:
            mock_service = AsyncMock()
            mock_service.generate_from_template = AsyncMock(
                return_value={
                    "generated_prompt": "Create an engaging Instagram carousel...",
                    "parameters": payload["parameters"]
                }
            )
            mock_get_service.return_value = mock_service

            async with AsyncClient(app=app, base_url="http://test") as client:
                response = await client.post("/api/v1/generate/from-template", json=payload)

                assert response.status_code == 200
                data = response.json()
                assert data["template_id"] == "social_media_instagram_carousel"
                assert "generated_prompt" in data


class TestABTestEndpoints:
    """Tests pour les endpoints de tests A/B"""

    @pytest.mark.asyncio
    async def test_create_ab_test_success(self):
        """Test la création réussie d'un test A/B"""
        payload = {
            "prompt_a": "Create a marketing post",
            "prompt_b": "Create an engaging Instagram carousel for young professionals",
            "content_type": "social_media",
            "test_name": "Instagram optimization test",
            "min_sample_size": 100,
            "success_metric": "engagement_rate"
        }

        with patch('app.api.v1.endpoints.get_service') as mock_get_service:
            mock_service = AsyncMock()
            mock_service.create_ab_test = AsyncMock(return_value="test_id_123")
            mock_get_service.return_value = mock_service

            async with AsyncClient(app=app, base_url="http://test") as client:
                response = await client.post("/api/v1/ab-test/create", json=payload)

                assert response.status_code == 200
                data = response.json()
                assert "test_id" in data
                assert data["status"] == "created"

    @pytest.mark.asyncio
    async def test_get_ab_test_results_success(self):
        """Test la récupération des résultats d'un test"""
        with patch('app.api.v1.endpoints.get_service') as mock_get_service:
            mock_service = AsyncMock()
            mock_service.get_ab_test_results = AsyncMock(
                return_value={
                    "test_id": "test_123",
                    "status": "in_progress",
                    "prompt_a": "Prompt A",
                    "prompt_b": "Prompt B",
                    "results_count_a": 50,
                    "results_count_b": 50
                }
            )
            mock_get_service.return_value = mock_service

            async with AsyncClient(app=app, base_url="http://test") as client:
                response = await client.get("/api/v1/ab-test/test_123")

                assert response.status_code == 200
                data = response.json()
                assert data["test_id"] == "test_123"

    @pytest.mark.asyncio
    async def test_get_ab_test_results_not_found(self):
        """Test la récupération d'un test inexistant"""
        with patch('app.api.v1.endpoints.get_service') as mock_get_service:
            mock_service = AsyncMock()
            mock_service.get_ab_test_results = AsyncMock(return_value=None)
            mock_get_service.return_value = mock_service

            async with AsyncClient(app=app, base_url="http://test") as client:
                response = await client.get("/api/v1/ab-test/nonexistent")

                assert response.status_code == 404


class TestTemplatesEndpoint:
    """Tests pour le endpoint de listing des templates"""

    @pytest.mark.asyncio
    async def test_list_templates_all(self):
        """Test le listing de tous les templates"""
        with patch('app.api.v1.endpoints.get_service') as mock_get_service:
            mock_service = AsyncMock()
            mock_service.get_templates = AsyncMock(
                return_value=[
                    {"template_id": "t1", "name": "Template 1", "category": "social"},
                    {"template_id": "t2", "name": "Template 2", "category": "email"}
                ]
            )
            mock_service.get_all_categories = AsyncMock(return_value=["social", "email"])
            mock_get_service.return_value = mock_service

            async with AsyncClient(app=app, base_url="http://test") as client:
                response = await client.get("/api/v1/templates")

                assert response.status_code == 200
                data = response.json()
                assert "templates" in data
                assert data["total"] == 2
                assert "categories" in data

    @pytest.mark.asyncio
    async def test_list_templates_by_category(self):
        """Test le filtering par catégorie"""
        with patch('app.api.v1.endpoints.get_service') as mock_get_service:
            mock_service = AsyncMock()
            mock_service.get_templates = AsyncMock(
                return_value=[
                    {"template_id": "t1", "name": "Template 1", "category": "social"}
                ]
            )
            mock_service.get_all_categories = AsyncMock(return_value=["social", "email"])
            mock_get_service.return_value = mock_service

            async with AsyncClient(app=app, base_url="http://test") as client:
                response = await client.get("/api/v1/templates?category=social_media")

                assert response.status_code == 200
                data = response.json()
                assert len(data["templates"]) == 1
