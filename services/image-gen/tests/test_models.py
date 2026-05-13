"""
Tests pour Image Generation Service
"""

import pytest
from app.models.requests import ImageGenerationRequest, ImageEditRequest
from app.models.responses import ImageGenerationResponse
from app.providers.base import ImageGenerationResult


class TestRequestModels:
    """Test request validation"""

    def test_valid_image_generation_request(self):
        """Test valid request"""
        request = ImageGenerationRequest(
            prompt="Un produit marketing élégant",
            model="stable-diffusion-1.5",
            size="768x768",
            num_inference_steps=50,
            guidance_scale=7.5,
            language="fr"
        )

        assert request.prompt == "Un produit marketing élégant"
        assert request.model == "stable-diffusion-1.5"
        assert request.num_inference_steps == 50

    def test_short_prompt_raises_error(self):
        """Test short prompt validation"""
        with pytest.raises(ValueError):
            ImageGenerationRequest(
                prompt="Court",  # < 10 caractères
                model="stable-diffusion-1.5"
            )

    def test_invalid_model_raises_error(self):
        """Test invalid model validation"""
        with pytest.raises(ValueError):
            ImageGenerationRequest(
                prompt="Un prompt valide de plus de 10 caractères",
                model="invalid-model"
            )

    def test_default_values(self):
        """Test default values"""
        request = ImageGenerationRequest(
            prompt="Un prompt de test valide"
        )

        assert request.model == "stable-diffusion-1.5"  # Default
        assert request.num_inference_steps == 50  # Default
        assert request.guidance_scale == 7.5  # Default
        assert request.language == "auto"  # Default


class TestResponseModels:
    """Test response models"""

    def test_generation_response(self):
        """Test generation response model"""
        response = ImageGenerationResponse(
            success=True,
            image_id="img_abc123",
            image_base64="iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==",
            image_format="PNG",
            width=768,
            height=768,
            model="stable-diffusion-1.5",
            provider="huggingface",
            prompt="Test prompt",
            steps=50,
            guidance_scale=7.5,
            generation_time_ms=5000
        )

        assert response.success is True
        assert response.model == "stable-diffusion-1.5"
        assert response.width == 768


@pytest.mark.asyncio
class TestProviderInterface:
    """Tests that verify the provider interface is implemented correctly"""

    async def test_provider_has_required_methods(self):
        """Test that HuggingFaceProvider has all required methods"""
        from app.providers.huggingface_provider import HuggingFaceProvider

        provider = HuggingFaceProvider()

        # Check that all abstract methods are implemented
        assert hasattr(provider, 'initialize')
        assert hasattr(provider, 'generate')
        assert hasattr(provider, 'edit_image')
        assert hasattr(provider, 'supports_model')
        assert hasattr(provider, 'health_check')
        assert hasattr(provider, 'get_model_info')

    async def test_provider_initialization(self):
        """Test provider can be initialized"""
        from app.providers.huggingface_provider import HuggingFaceProvider

        provider = HuggingFaceProvider()

        # Should not raise any errors
        await provider.initialize()

        assert provider.device is not None


@pytest.mark.asyncio
class TestConfiguration:
    """Test configuration loading"""

    def test_config_loading(self):
        """Test that config can be loaded"""
        from app.core.config import ModelConfig

        config = ModelConfig()

        assert config.config is not None
        assert "models" in config.config

    def test_model_info_retrieval(self):
        """Test getting model information"""
        from app.core.config import ModelConfig

        config = ModelConfig()

        info = config.get_model_info("stable-diffusion-1.5")

        assert info is not None
        assert "name" in info
        assert "parameters" in info

    def test_fallback_models(self):
        """Test fallback chain retrieval"""
        from app.core.config import ModelConfig

        config = ModelConfig()

        fallbacks = config.get_fallback_models("sdxl-base-1.0")

        assert isinstance(fallbacks, list)
        # Should have stable-diffusion-2.1 or stable-diffusion-1.5 as fallback
        assert "stable-diffusion-2.1" in fallbacks or "stable-diffusion-1.5" in fallbacks
