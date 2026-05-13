"""
Tests pour les providers LLM
"""

import pytest
from unittest.mock import Mock, AsyncMock, patch

from app.providers.base import BasePromptProvider
from app.providers.huggingface_provider import HuggingFacePromptProvider
from app.models.responses import PromptOptimizationResult


class TestBasePromptProvider:
    """Tests pour l'interface BasePromptProvider"""

    def test_base_provider_is_abstract(self):
        """Vérifie que BasePromptProvider ne peut pas être instancié directement"""
        with pytest.raises(TypeError):
            BasePromptProvider()


class TestHuggingFacePromptProvider:
    """Tests pour HuggingFacePromptProvider"""

    @pytest.fixture
    def provider(self):
        """Crée une instance du provider pour les tests"""
        return HuggingFacePromptProvider(
            model_name="phi-3-3.8b",
            temperature=0.7,
            max_iterations=3
        )

    def test_initialization(self, provider):
        """Test l'initialisation du provider"""
        assert provider.model_name == "phi-3-3.8b"
        assert provider.temperature == 0.7
        assert provider.max_iterations == 3
        assert provider.model is None  # Pas encore chargé

    @pytest.mark.asyncio
    async def test_initialize(self, provider):
        """Test l'initialisation du modèle"""
        with patch.object(provider, '_load_model') as mock_load:
            mock_load.return_value = Mock()

            await provider.initialize()

            mock_load.assert_called_once()
            assert provider.model is not None

    @pytest.mark.asyncio
    async def test_optimize_basic(self, provider):
        """Test l'optimisation basique d'un prompt"""
        # Mock le modèle
        mock_model = AsyncMock()
        mock_model.generate.return_value = "Optimized prompt with details"
        provider.model = mock_model

        result = await provider.optimize(
            prompt="Create a marketing post",
            content_type="social_media",
            target_audience="professionals",
            goal="engagement",
            language="en",
            optimization_level="standard"
        )

        assert isinstance(result, PromptOptimizationResult)
        assert result.original_prompt == "Create a marketing post"
        assert result.optimized_prompt == "Optimized prompt with details"
        assert result.score > 0

    @pytest.mark.asyncio
    async def test_analyze_prompt(self, provider):
        """Test l'analyse d'un prompt"""
        # Mock le tokenizer
        provider.tokenizer = Mock()
        provider.tokenizer.return_value = {"input_ids": [1, 2, 3, 4, 5]}

        result = await provider.analyze_prompt("Test prompt")

        assert "length" in result
        assert "complexity" in result
        assert "clarity" in result

    @pytest.mark.asyncio
    async def test_cleanup(self, provider):
        """Test le nettoyage des ressources"""
        provider.model = Mock()

        await provider.cleanup()

        assert provider.model is None

    @pytest.mark.asyncio
    async def test_optimize_with_brand_guidelines(self, provider):
        """Test l'optimisation avec guidelines de marque"""
        mock_model = AsyncMock()
        mock_model.generate.return_value = "Brand-aligned optimized prompt"
        provider.model = mock_model

        result = await provider.optimize(
            prompt="Create content",
            content_type="email",
            target_audience="customers",
            goal="conversion",
            language="en",
            optimization_level="standard",
            brand_guidelines="Professional and concise"
        )

        assert "Brand-aligned" in result.optimized_prompt
        assert result.metadata.get("brand_guidelines") == "Professional and concise"

    @pytest.mark.asyncio
    async def test_optimize_error_handling(self, provider):
        """Test la gestion des erreurs lors de l'optimisation"""
        provider.model = Mock()
        provider.model.generate.side_effect = Exception("Model error")

        with pytest.raises(Exception):
            await provider.optimize(
                prompt="Test",
                content_type="social",
                target_audience="test",
                goal="test",
                language="en",
                optimization_level="standard"
            )

    def test_build_optimization_prompt(self, provider):
        """Test la construction du prompt d'optimisation"""
        prompt = provider._build_optimization_prompt(
            original_prompt="Create a post",
            content_type="social_media",
            target_audience="young professionals",
            goal="engagement",
            language="en",
            brand_guidelines="Friendly tone",
            context="Product launch"
        )

        assert "Create a post" in prompt
        assert "social_media" in prompt
        assert "young professionals" in prompt
        assert "engagement" in prompt
        assert "Friendly tone" in prompt
        assert "Product launch" in prompt
