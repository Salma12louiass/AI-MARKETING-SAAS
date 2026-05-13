"""
Tests pour les services métier
"""

import pytest
from unittest.mock import Mock, AsyncMock, patch
import hashlib

from app.services.prompt_engineering_service import PromptEngineeringService
from app.services.template_manager import TemplateManager
from app.services.ab_testing_manager import ABTestingManager, ABTest
from app.models.responses import PromptOptimizationResult


class TestTemplateManager:
    """Tests pour TemplateManager"""

    @pytest.fixture
    def template_manager(self, tmp_path):
        """Crée un manager avec un dossier temporaire"""
        return TemplateManager(templates_dir=tmp_path)

    def test_initialization(self, template_manager):
        """Test l'initialisation du manager"""
        assert template_manager.templates_dir is not None
        assert len(template_manager.templates) == 0

    @pytest.mark.asyncio
    async def test_load_templates(self, template_manager, tmp_path):
        """Test le chargement des templates"""
        # Créer un template de test
        import json
        template_file = tmp_path / "test_template.json"
        template_data = {
            "template_id": "test",
            "name": "Test Template",
            "category": "test",
            "prompt_template": "Test prompt for {product}",
            "parameters": [
                {"name": "product", "type": "string", "required": True}
            ]
        }
        template_file.write_text(json.dumps(template_data))

        await template_manager.load_templates()

        assert "test" in template_manager.templates
        assert template_manager.templates["test"]["name"] == "Test Template"

    @pytest.mark.asyncio
    async def test_generate_from_template(self, template_manager):
        """Test la génération depuis un template"""
        # Ajouter un template manuellement
        template_manager.templates["test"] = {
            "prompt_template": "Create content for {product} targeting {audience}",
            "parameters": {
                "product": {"type": "string", "required": True},
                "audience": {"type": "string", "required": True}
            }
        }

        result = await template_manager.generate_from_template(
            template_id="test",
            parameters={
                "product": "Fitness App",
                "audience": "athletes"
            }
        )

        assert "Fitness App" in result
        assert "athletes" in result

    def test_get_template_categories(self, template_manager):
        """Test la récupération des catégories"""
        template_manager.templates = {
            "template1": {"category": "social_media"},
            "template2": {"category": "email"},
            "template3": {"category": "social_media"}
        }

        categories = template_manager.get_categories()

        assert "social_media" in categories
        assert "email" in categories
        assert len(categories) == 2


class TestABTestingManager:
    """Tests pour ABTestingManager"""

    @pytest.fixture
    def ab_manager(self):
        """Crée un manager de tests A/B"""
        return ABTestingManager()

    @pytest.mark.asyncio
    async def test_create_test(self, ab_manager):
        """Test la création d'un test A/B"""
        test_id = await ab_manager.create_test(
            prompt_a="Prompt A",
            prompt_b="Prompt B",
            content_type="social_media",
            test_name="Test 1",
            min_sample_size=100,
            success_metric="engagement_rate"
        )

        assert test_id is not None
        assert len(test_id) == 12  # MD5 hash tronqué
        assert test_id in ab_manager.tests

    @pytest.mark.asyncio
    async def test_record_metric(self, ab_manager):
        """Test l'enregistrement d'une métrique"""
        test_id = await ab_manager.create_test(
            prompt_a="A",
            prompt_b="B",
            content_type="test",
            test_name="Test",
            min_sample_size=10,
            success_metric="engagement"
        )

        await ab_manager.record_metric(
            test_id=test_id,
            variant="a",
            value=0.85,
            metric="engagement_rate"
        )

        test = ab_manager.tests[test_id]
        assert len(test.results_a) == 1
        assert test.results_a[0] == 0.85

    @pytest.mark.asyncio
    async def test_get_results_incomplete(self, ab_manager):
        """Test la récupération de résultats pour un test incomplet"""
        test_id = await ab_manager.create_test(
            prompt_a="A",
            prompt_b="B",
            content_type="test",
            test_name="Test",
            min_sample_size=100,
            success_metric="engagement"
        )

        results = await ab_manager.get_results(test_id)

        assert results["status"] == "in_progress"
        assert "winner" not in results

    @pytest.mark.asyncio
    async def test_analyze_test_results(self, ab_manager):
        """Test l'analyse des résultats d'un test"""
        test_id = await ab_manager.create_test(
            prompt_a="A",
            prompt_b="B",
            content_type="test",
            test_name="Test",
            min_sample_size=10,
            success_metric="engagement"
        )

        # Enregistrer suffisamment de données
        for i in range(10):
            await ab_manager.record_metric(test_id, "a", 0.8 + (i * 0.01), "engagement")
            await ab_manager.record_metric(test_id, "b", 0.7 + (i * 0.01), "engagement")

        await ab_manager._analyze_test_results(ab_manager.tests[test_id])

        assert ab_manager.tests[test_id].status == "completed"
        assert ab_manager.tests[test_id].winner == "a"

    @pytest.mark.asyncio
    async def test_calculate_statistics(self, ab_manager):
        """Test le calcul des statistiques"""
        test = ABTest(
            test_id="test1",
            prompt_a="A",
            prompt_b="B",
            content_type="test",
            test_name="Test",
            min_sample_size=10,
            success_metric="engagement",
            results_a=[0.8, 0.85, 0.9],
            results_b=[0.7, 0.75, 0.8]
        )

        stats = await ab_manager._calculate_statistics(test)

        assert "avg_a" in stats
        assert "avg_b" in stats
        assert stats["avg_a"] > stats["avg_b"]
        assert stats["improvement"] > 0


class TestPromptEngineeringService:
    """Tests pour PromptEngineeringService"""

    @pytest.fixture
    def mock_provider(self):
        """Crée un provider mock"""
        provider = Mock()
        provider.optimize = AsyncMock(
            return_value=PromptOptimizationResult(
                original_prompt="Original",
                optimized_prompt="Optimized",
                improvements=["Added detail"],
                score=8.5,
                reasoning="Better prompt",
                confidence=0.9,
                optimization_time_ms=1000,
                suggestions=["Test A/B"],
                metadata={}
            )
        )
        return provider

    @pytest.fixture
    def service(self, mock_provider):
        """Crée une instance du service"""
        service = PromptEngineeringService(provider=mock_provider)
        return service

    @pytest.mark.asyncio
    async def test_optimize_prompt(self, service, mock_provider):
        """Test l'optimisation d'un prompt"""
        result = await service.optimize_prompt(
            prompt="Create a post",
            content_type="social_media",
            target_audience="professionals",
            goal="engagement",
            language="en",
            optimization_level="standard"
        )

        assert result.original_prompt == "Original"
        assert result.optimized_prompt == "Optimized"
        mock_provider.optimize.assert_called_once()

    @pytest.mark.asyncio
    async def test_generate_from_template(self, service):
        """Test la génération depuis un template"""
        # Ajouter un template au manager
        service.template_manager.templates["test"] = {
            "prompt_template": "Create content for {product}",
            "parameters": {
                "product": {"type": "string", "required": True}
            }
        }

        result = await service.generate_from_template(
            template_id="test",
            parameters={"product": "Fitness App"}
        )

        assert "generated_prompt" in result
        assert "Fitness App" in result["generated_prompt"]

    @pytest.mark.asyncio
    async def test_create_ab_test(self, service):
        """Test la création d'un test A/B"""
        test_id = await service.create_ab_test(
            prompt_a="Prompt A",
            prompt_b="Prompt B",
            content_type="social_media",
            test_name="Test 1",
            min_sample_size=100,
            success_metric="engagement_rate"
        )

        assert test_id is not None
        assert test_id in service.ab_manager.tests

    @pytest.mark.asyncio
    async def test_get_ab_test_results(self, service):
        """Test la récupération des résultats d'un test A/B"""
        test_id = await service.create_ab_test(
            prompt_a="A",
            prompt_b="B",
            content_type="test",
            test_name="Test",
            min_sample_size=10,
            success_metric="engagement"
        )

        results = await service.get_ab_test_results(test_id)

        assert results["test_id"] == test_id
        assert results["status"] == "in_progress"

    @pytest.mark.asyncio
    async def test_health_check(self, service):
        """Test le health check"""
        is_healthy = await service.health_check()

        assert is_healthy is True

    @pytest.mark.asyncio
    async def test_get_templates(self, service):
        """Test la récupération des templates"""
        service.template_manager.templates = {
            "template1": {"template_id": "t1", "name": "Template 1", "category": "social"},
            "template2": {"template_id": "t2", "name": "Template 2", "category": "email"}
        }

        templates = await service.get_templates()

        assert len(templates) == 2

    @pytest.mark.asyncio
    async def test_get_templates_by_category(self, service):
        """Test le filtrage des templates par catégorie"""
        service.template_manager.templates = {
            "template1": {"template_id": "t1", "name": "Template 1", "category": "social"},
            "template2": {"template_id": "t2", "name": "Template 2", "category": "email"}
        }

        templates = await service.get_templates(category="social")

        assert len(templates) == 1
        assert templates[0]["category"] == "social"

    def test_get_all_categories(self, service):
        """Test la récupération de toutes les catégories"""
        service.template_manager.templates = {
            "template1": {"category": "social_media"},
            "template2": {"category": "email"},
            "template3": {"category": "social_media"}
        }

        categories = service.get_all_categories()

        assert "social_media" in categories
        assert "email" in categories
