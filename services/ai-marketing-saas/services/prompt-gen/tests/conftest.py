"""
Configuration pytest pour les tests
"""

import pytest
import asyncio
import sys
import os

# Ajouter le répertoire parent au path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


@pytest.fixture(scope="session")
def event_loop():
    """
    Crée une boucle d'événements pour les tests async
    """
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def mock_prompt_optimization_result():
    """
    Fixture pour un résultat d'optimisation mock
    """
    from app.models.responses import PromptOptimizationResult

    return PromptOptimizationResult(
        original_prompt="Create a marketing post",
        optimized_prompt="Create an engaging Instagram post targeting young professionals (25-35) for our new productivity app. Highlight how it saves 2+ hours daily with a relatable pain point about time management, include a clear CTA to download the free trial, and use a professional yet conversational tone with relevant hashtags.",
        improvements=[
            "Added specific target audience demographics",
            "Included concrete benefit quantification",
            "Specified platform requirements",
            "Added call-to-action details"
        ],
        score=8.5,
        reasoning="The optimized prompt provides specific constraints, target audience details, and measurable outcomes for AI generation",
        confidence=0.87,
        optimization_time_ms=1250,
        suggestions=[
            "Consider A/B testing this prompt with different audience segments"
        ],
        metadata={
            "model_used": "phi-3-3.8b",
            "optimization_level": "standard",
            "iterations": 1
        }
    )


@pytest.fixture
def sample_template_data():
    """
    Fixture pour des données de template
    """
    return {
        "template_id": "test_instagram_carousel",
        "name": "Test Instagram Carousel",
        "category": "social_media",
        "description": "Template de test pour Instagram",
        "prompt_template": "Create an Instagram carousel for {product} targeting {audience}. Tone: {tone}",
        "parameters": [
            {
                "name": "product",
                "type": "string",
                "required": True,
                "description": "Product name"
            },
            {
                "name": "audience",
                "type": "string",
                "required": True,
                "description": "Target audience"
            },
            {
                "name": "tone",
                "type": "string",
                "required": False,
                "enum": ["professional", "casual", "excited"],
                "description": "Tone of voice"
            }
        ],
        "best_practices": [
            "Use high-quality visuals",
            "Keep text concise"
        ],
        "use_cases": [
            "Product launches",
            "Brand awareness"
        ]
    }


@pytest.fixture
def sample_ab_test_data():
    """
    Fixture pour des données de test A/B
    """
    return {
        "prompt_a": "Create a marketing post for our product",
        "prompt_b": "Create an engaging Instagram carousel showcasing our product benefits for young professionals aged 25-35, highlighting time savings and including a clear CTA for free trial download",
        "content_type": "social_media",
        "test_name": "Instagram post optimization - Specificity test",
        "min_sample_size": 100,
        "success_metric": "engagement_rate"
    }
