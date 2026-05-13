"""
Tests d'intégration - Version unitaire (sans serveur HTTP)
"""

import pytest


class TestPromptEnhancement:
    """Tests de l'amélioration des prompts"""

    def test_french_prompt_enhancement(self):
        """Test l'amélioration d'un prompt français"""
        from app.utils.prompt_enhancer import prompt_enhancer
        
        enhanced, lang = prompt_enhancer.enhance_prompt(
            prompt="une chaussure rouge",
            language="fr",
            is_marketing=True
        )
        
        assert lang == "fr"
        assert "haute qualité" in enhanced
        assert "chaussure rouge" in enhanced

    def test_english_prompt_enhancement(self):
        """Test l'amélioration d'un prompt anglais"""
        from app.utils.prompt_enhancer import prompt_enhancer
        
        enhanced, lang = prompt_enhancer.enhance_prompt(
            prompt="a red shoe",
            language="en",
            is_marketing=True
        )
        
        assert lang == "en"
        assert "high quality" in enhanced
        assert "red shoe" in enhanced

    def test_auto_language_detection_french(self):
        """Test la détection automatique du français"""
        from app.utils.prompt_enhancer import prompt_enhancer
        
        enhanced, lang = prompt_enhancer.enhance_prompt(
            prompt="une belle voiture",
            language="auto"
        )
        assert lang == "fr"
    
    def test_auto_language_detection_english(self):
        """Test la détection automatique de l'anglais"""
        from app.utils.prompt_enhancer import prompt_enhancer
        
        enhanced, lang = prompt_enhancer.enhance_prompt(
            prompt="a beautiful car",
            language="auto"
        )
        assert lang == "en"

    def test_spanish_prompt(self):
        """Test prompt espagnol"""
        from app.utils.prompt_enhancer import prompt_enhancer
        
        enhanced, lang = prompt_enhancer.enhance_prompt(
            prompt="un gato negro",
            language="es"
        )
        assert lang == "es"
        assert "alta calidad" in enhanced

    def test_german_prompt(self):
        """Test prompt allemand"""
        from app.utils.prompt_enhancer import prompt_enhancer
        
        enhanced, lang = prompt_enhancer.enhance_prompt(
            prompt="eine schwarze Katze",
            language="de"
        )
        assert lang == "de"
        assert "hohe Qualität" in enhanced


class TestCacheService:
    """Tests du service de cache"""

    def test_cache_key_generation(self):
        """Test la génération des clés de cache"""
        from app.services.cache_service import CacheService
        
        cache = CacheService(redis_url="redis://localhost:9999/0")
        
        # Créer une clé de test manuellement
        key1 = cache._generate_key("a cat", "model1", 512, 512, 20)
        key2 = cache._generate_key("a cat", "model1", 512, 512, 20)
        key3 = cache._generate_key("a dog", "model1", 512, 512, 20)
        
        # Même prompt = même clé
        assert key1 == key2
        # Prompt différent = clé différente
        assert key1 != key3
        assert "img:" in key1

    def test_cache_key_with_different_steps(self):
        """Test que les steps influencent la clé"""
        from app.services.cache_service import CacheService
        
        cache = CacheService(redis_url="redis://localhost:9999/0")
        
        key1 = cache._generate_key("a cat", "model1", 512, 512, 15)
        key2 = cache._generate_key("a cat", "model1", 512, 512, 20)
        
        assert key1 != key2


class TestHuggingFaceProvider:
    """Tests du provider HuggingFace"""

    def test_supports_model(self):
        """Test la détection des modèles supportés"""
        from app.providers.huggingface_provider import HuggingFaceProvider
        
        provider = HuggingFaceProvider()
        
        assert provider.supports_model("stable-diffusion-1.5") == True
        assert provider.supports_model("modele-inexistant") == False

    def test_model_mappings_exist(self):
        """Test que les mappings de modèles existent"""
        from app.providers.huggingface_provider import HuggingFaceProvider
        
        provider = HuggingFaceProvider()
        assert len(provider.MODEL_MAPPINGS) > 0
        assert "stable-diffusion-1.5" in provider.MODEL_MAPPINGS


class TestModelsResponse:
    """Tests des réponses modèles"""

    def test_models_response_structure(self):
        """Test la structure de la réponse /models"""
        from app.api.v1.endpoints import ModelsListResponse, ModelInfoResponse
        
        # Vérifier que les classes existent
        assert ModelsListResponse is not None
        assert ModelInfoResponse is not None


class TestImageGenerationResponse:
    """Tests de la réponse de génération"""

    def test_response_structure(self):
        """Test la structure de la réponse"""
        from app.models.responses import ImageGenerationResponse
        
        response = ImageGenerationResponse(
            success=True,
            image_id="test_123",
            image_base64="test",
            image_format="PNG",
            width=512,
            height=512,
            model="test",
            provider="test",
            prompt="test",
            negative_prompt=None,
            seed=None,
            steps=20,
            guidance_scale=7.5,
            generation_time_ms=1000,
            cache_hit=False
        )
        
        assert response.success == True
        assert response.image_id == "test_123"
        assert response.width == 512


class TestHealthResponse:
    """Tests de la réponse health"""

    def test_health_response_structure(self):
        """Test la structure de la réponse health"""
        from app.models.responses import HealthResponse
        
        response = HealthResponse(
            status="healthy",
            service="image-generation-service",
            version="1.0.0",
            uptime_seconds=123,
            models_loaded=[],
            cache_status="disabled"
        )
        
        assert response.status == "healthy"
        assert response.service == "image-generation-service"