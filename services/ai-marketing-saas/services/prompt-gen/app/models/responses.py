"""
Pydantic Models for Response Validation
Modèles de validation des réponses de l'API
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from enum import Enum


class OptimizationScore(str, Enum):
    """Niveaux de score d'optimisation"""
    EXCELLENT = "excellent"
    GOOD = "good"
    MODERATE = "moderate"
    NEEDS_IMPROVEMENT = "needs_improvement"


class PromptOptimizationResponse(BaseModel):
    """Response après optimisation de prompt"""

    original_prompt: str = Field(..., description="Prompt original")
    optimized_prompt: str = Field(..., description="Prompt optimisé")

    improvements: List[str] = Field(..., description="Liste des améliorations apportées")
    score: OptimizationScore = Field(..., description="Score de l'optimisation")

    reasoning: str = Field(..., description="Explication des changements")

    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence dans l'optimisation")

    optimization_time_ms: int = Field(..., description="Temps d'optimisation en ms")

    suggestions: List[str] = Field(default_factory=list, description="Suggestions supplémentaires")

    metadata: Dict[str, Any] = Field(default_factory=dict, description="Métadonnées additionnelles")

    created_at: datetime = Field(default_factory=datetime.now, description="Timestamp de création")

    class Config:
        json_schema_extra = {
            "example": {
                "original_prompt": "Generate a product description for running shoes",
                "optimized_prompt": "Create a compelling product description for high-performance running shoes, highlighting key features, benefits, and emotional appeal for fitness enthusiasts",
                "improvements": ["Added specificity", "Emotional appeal", "Target audience focus"],
                "score": "good",
                "reasoning": "Enhanced the prompt with specific details and emotional language",
                "confidence": 0.85,
                "optimization_time_ms": 450
            }
        }


class TemplateInfo(BaseModel):
    """Informations sur un template"""

    template_id: str = Field(..., description="ID unique du template")
    name: str = Field(..., description="Nom du template")
    category: str = Field(..., description="Catégorie (ex: social_media, email)")
    description: str = Field(..., description="Description du template")

    parameters: List[Dict[str, Any]] = Field(..., description="Paramètres du template")

    best_practices: List[str] = Field(default_factory=list, description="Best practices")

    use_cases: List[str] = Field(..., description="Cas d'usage recommandés")

    success_rate: Optional[float] = Field(None, description="Taux de succès observé")

    created_at: datetime = Field(default_factory=datetime.now)


class TemplateGenerationResponse(BaseModel):
    """Response après génération depuis template"""

    template_id: str = Field(..., description="ID du template utilisé")
    generated_prompt: str = Field(..., description="Prompt généré")

    parameters_used: Dict[str, Any] = Field(..., description="Paramètres utilisés")

    quality_score: OptimizationScore = Field(..., description="Score de qualité")

    generation_time_ms: int = Field(..., description="Temps de génération en ms")

    variations: List[str] = Field(default_factory=list, description="Variations générées")

    tips: List[str] = Field(default_factory=list, description="Conseils d'utilisation")

    metadata: Dict[str, Any] = Field(default_factory=dict, description="Métadonnées")


class ABTestResult(BaseModel):
    """Résultats d'un test A/B"""

    test_id: str = Field(..., description="ID unique du test")
    test_name: str = Field(..., description="Nom du test")

    prompt_a: str = Field(..., description="Prompt A original")
    prompt_b: str = Field(..., description="Prompt B original")

    winner: str = Field(..., description="Prompt gagnant (A ou B)")

    confidence: float = Field(..., ge=0.0, le=1.0, description="Confiance statistique")

    improvement_percentage: float = Field(..., description="Amélioration en %")

    sample_size: int = Field(..., description="Taille de l'échantillon")

    metrics: Dict[str, float] = Field(..., description="Métriques détaillées")

    recommendation: str = Field(..., description="Recommandation")

    created_at: datetime = Field(default_factory=datetime.now)


class TemplatesListResponse(BaseModel):
    """Response pour la liste des templates"""

    templates: Dict[str, TemplateInfo] = Field(..., description="Templates disponibles")
    total: int = Field(..., description="Nombre total de templates")

    categories: List[str] = Field(..., description="Catégories disponibles")


class HealthResponse(BaseModel):
    """Response pour le health check"""

    status: str = Field(..., description="Statut du service: healthy/unhealthy")
    service: str = Field(default="prompt-engineering", description="Nom du service")
    version: str = Field(..., description="Version du service")

    templates_count: int = Field(default=0, description="Nombre de templates chargés")
    cache_status: str = Field(default="unknown", description="Statut du cache Redis")

    uptime_seconds: float = Field(..., description="Temps depuis démarrage (secondes)")
