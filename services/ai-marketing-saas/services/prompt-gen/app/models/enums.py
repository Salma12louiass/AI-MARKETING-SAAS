"""
Enumerations pour le service Prompt Engineering
"""

from enum import Enum


class PromptQuality(str, Enum):
    """Niveaux de qualité de prompt"""
    EXCELLENT = "excellent"
    GOOD = "good"
    MODERATE = "moderate"
    POOR = "poor"


class OptimizationTechnique(str, Enum):
    """Techniques d'optimisation disponibles"""
    BASIC_CORRECTION = "basic_correction"
    CONTEXTUAL_ENHANCEMENT = "contextual_enhancement"
    AUDIENCE_TARGETING = "audience_targeting"
    EMOTIONAL_APPEAL = "emotional_appeal"
    SPECIFICITY_INCREASE = "specificity_increase"
    KEYWORD_OPTIMIZATION = "keyword_optimization"
    STRUCTURE_IMPROVEMENT = "structure_improvement"


class TemplateCategory(str, Enum):
    """Catégories de templates"""
    SOCIAL_MEDIA = "social_media"
    EMAIL_MARKETING = "email_marketing"
    ADVERTISEMENT = "advertisement"
    PRODUCT_DESCRIPTION = "product_description"
    VIDEO_SCRIPT = "video_script"
    LANDING_PAGE = "landing_page"
    BLOG_CONTENT = "blog_content"
    PRESS_RELEASE = "press_release"
