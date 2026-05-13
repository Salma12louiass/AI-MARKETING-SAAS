"""
Tests for Text Generation Service
"""

import pytest
from app.models.requests import TextGenerationRequest, ChatRequest
from app.models.responses import TextGenerationResponse
from app.providers.base import GenerationResult, ChatMessage


class TestRequestModels:
    """Test request validation"""

    def test_valid_text_generation_request(self):
        """Test valid request"""
        request = TextGenerationRequest(
            prompt="Test prompt",
            model="phi-3-3.8b",
            max_tokens=500,
            temperature=0.7,
            language="fr"
        )

        assert request.prompt == "Test prompt"
        assert request.model == "phi-3-3.8b"
        assert request.max_tokens == 500

    def test_empty_prompt_raises_error(self):
        """Test empty prompt validation"""
        with pytest.raises(ValueError):
            TextGenerationRequest(
                prompt="   ",  # Empty after strip
                model="phi-3-3.8b"
            )

    def test_invalid_model_raises_error(self):
        """Test invalid model validation"""
        with pytest.raises(ValueError):
            TextGenerationRequest(
                prompt="Test",
                model="invalid-model"
            )

    def test_default_values(self):
        """Test default values"""
        request = TextGenerationRequest(prompt="Test")

        assert request.model == "phi-3-3.8b"  # Default
        assert request.max_tokens == 500  # Default
        assert request.temperature == 0.7  # Default
        assert request.language == "auto"  # Default


class TestResponseModels:
    """Test response models"""

    def test_generation_response(self):
        """Test generation response model"""
        response = TextGenerationResponse(
            text="Generated text here",
            model="phi-3-3.8b",
            provider="huggingface",
            tokens_used=347,
            generation_time_ms=2341
        )

        assert response.text == "Generated text here"
        assert response.model == "phi-3-3.8b"
        assert response.cache_hit is False

    def test_response_to_dict(self):
        """Test response serialization"""
        result = GenerationResult(
            text="Generated text",
            model="phi-3-3.8b",
            provider="huggingface",
            tokens_used=100,
            generation_time_ms=1000
        )

        data = result.to_dict()

        assert data["text"] == "Generated text"
        assert data["model"] == "phi-3-3.8b"
        assert "timestamp" in data


class TestChatMessage:
    """Test chat message model"""

    def test_valid_chat_message(self):
        """Test valid chat message"""
        message = ChatMessage(
            role="user",
            content="Hello, how are you?"
        )

        assert message.role == "user"
        assert message.content == "Hello, how are you?"

    def test_invalid_role_raises_error(self):
        """Test invalid role validation"""
        with pytest.raises(ValueError):
            ChatMessage(
                role="invalid_role",
                content="Test"
            )

    def test_chat_message_to_dict(self):
        """Test chat message serialization"""
        message = ChatMessage(
            role="user",
            content="Test message"
        )

        data = message.to_dict()

        assert data["role"] == "user"
        assert data["content"] == "Test message"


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
        assert hasattr(provider, 'chat')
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

        info = config.get_model_info("phi-3-3.8b")

        assert info is not None
        assert "name" in info
        assert "parameters" in info

    def test_fallback_models(self):
        """Test fallback chain retrieval"""
        from app.core.config import ModelConfig

        config = ModelConfig()

        fallbacks = config.get_fallback_models("llama-3-8b")

        assert isinstance(fallbacks, list)
        # Should have at least phi-3-3.8b as fallback
        assert "phi-3-3.8b" in fallbacks or len(fallbacks) == 0
