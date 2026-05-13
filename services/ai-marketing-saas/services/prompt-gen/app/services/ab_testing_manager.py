"""
A/B Testing Manager Service
Gestion des tests A/B pour prompts
"""

import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
import hashlib
import json

logger = logging.getLogger(__name__)


@dataclass
class ABTest:
    """Test A/B"""
    test_id: str
    test_name: str
    prompt_a: str
    prompt_b: str
    content_type: str
    created_at: datetime
    min_sample_size: int
    success_metric: str

    results_a: List[Dict[str, Any]] = field(default_factory=list)
    results_b: List[Dict[str, Any]] = field(default_factory=list)

    status: str = "running"  # running, completed, cancelled
    winner: Optional[str] = None
    confidence: float = 0.0
    improvement_percentage: float = 0.0


class ABTestingManager:
    """
    Service de gestion des tests A/B pour prompts

    Responsabilités :
    - Créer et gérer les tests A/B
    - Collecter les résultats
    - Analyser et déterminer le gagnant
    - Calculer la signification statistique
    """

    def __init__(self):
        self.active_tests: Dict[str, ABTest] = {}
        self.completed_tests: Dict[str, ABTest] = {}

        logger.info("ABTestingManager initialized")

    async def create_test(
        self,
        prompt_a: str,
        prompt_b: str,
        content_type: str,
        test_name: str,
        min_sample_size: int = 100,
        success_metric: str = "engagement_rate"
    ) -> str:
        """
        Crée un nouveau test A/B

        Returns:
            ID du test créé
        """
        # Générer un ID unique
        test_id = hashlib.md5(
            f"{test_name}:{prompt_a}:{prompt_b}:{datetime.now().isoformat()}".encode()
        ).hexdigest()[:12]

        # Créer le test
        test = ABTest(
            test_id=test_id,
            test_name=test_name,
            prompt_a=prompt_a,
            prompt_b=prompt_b,
            content_type=content_type,
            created_at=datetime.now(),
            min_sample_size=min_sample_size,
            success_metric=success_metric
        )

        self.active_tests[test_id] = test

        logger.info(f"A/B test created: {test_id} - {test_name}")

        return test_id

    async def record_result(
        self,
        test_id: str,
        variation: str,  # "A" ou "B"
        result: Dict[str, Any]
    ) -> bool:
        """
        Enregistre un résultat pour un test

        Args:
            test_id: ID du test
            variation: Variation ("A" ou "B")
            result: Résultat à enregistrer

        Returns:
            True si enregistré avec succès
        """
        test = self.active_tests.get(test_id)
        if not test:
            logger.error(f"Test {test_id} not found")
            return False

        try:
            if variation.upper() == "A":
                test.results_a.append(result)
            elif variation.upper() == "B":
                test.results_b.append(result)
            else:
                logger.error(f"Invalid variation: {variation}")
                return False

            # Vérifier si le test est complet
            await self._check_test_completion(test)

            return True

        except Exception as e:
            logger.error(f"Failed to record result: {e}")
            return False

    async def _check_test_completion(self, test: ABTest) -> None:
        """Vérifie si le test est complet et l'analyse si nécessaire"""
        total_results = len(test.results_a) + len(test.results_b)

        if total_results >= test.min_sample_size and test.status == "running":
            # Analyser les résultats
            await self._analyze_test_results(test)

    async def _analyze_test_results(self, test: ABTest) -> None:
        """Analyse les résultats et détermine le gagnant"""

        try:
            # Calculer les moyennes pour chaque variation
            metric_a_values = [r.get(test.success_metric, 0) for r in test.results_a]
            metric_b_values = [r.get(test.success_metric, 0) for r in test.results_b]

            avg_a = sum(metric_a_values) / len(metric_a_values) if metric_a_values else 0
            avg_b = sum(metric_b_values) / len(metric_b_values) if metric_b_values else 0

            # Déterminer le gagnant
            if avg_a > avg_b:
                test.winner = "A"
                test.improvement_percentage = ((avg_a - avg_b) / avg_b * 100) if avg_b > 0 else 0
            elif avg_b > avg_a:
                test.winner = "B"
                test.improvement_percentage = ((avg_b - avg_a) / avg_a * 100) if avg_a > 0 else 0
            else:
                test.winner = "tie"
                test.improvement_percentage = 0

            # Calculer la confiance (statistique simple)
            test.confidence = min(0.95, total_results / (test.min_sample_size * 2))

            test.status = "completed"

            # Déplacer vers les tests complétés
            self.completed_tests[test.test_id] = test
            del self.active_tests[test.test_id]

            logger.info(
                f"A/B test {test.test_id} completed. "
                f"Winner: {test.winner}, "
                f"Improvement: {test.improvement_percentage:.1f}%"
            )

        except Exception as e:
            logger.error(f"Failed to analyze test results: {e}")

    async def get_test_results(self, test_id: str) -> Optional[Dict[str, Any]]:
        """
        Retourne les résultats d'un test

        Returns:
            Résultats du test ou None si non trouvé
        """
        # Chercher dans les tests actifs et complétés
        test = self.active_tests.get(test_id) or self.completed_tests.get(test_id)

        if not test:
            return None

        return {
            "test_id": test.test_id,
            "test_name": test.test_name,
            "prompt_a": test.prompt_a,
            "prompt_b": test.prompt_b,
            "content_type": test.content_type,
            "status": test.status,
            "winner": test.winner,
            "confidence": test.confidence,
            "improvement_percentage": test.improvement_percentage,
            "sample_size": len(test.results_a) + len(test.results_b),
            "metric_a_avg": sum(r.get(test.success_metric, 0) for r in test.results_a) / len(test.results_a) if test.results_a else 0,
            "metric_b_avg": sum(r.get(test.success_metric, 0) for r in test.results_b) / len(test.results_b) if test.results_b else 0
        }

    async def get_all_tests(self) -> Dict[str, Dict[str, Any]]:
        """Retourne tous les tests (actifs et complétés)"""
        all_tests = {}

        for test_id, test in self.active_tests.items():
            all_tests[test_id] = {
                "test_id": test.test_id,
                "test_name": test.test_name,
                "status": test.status,
                "sample_size": len(test.results_a) + len(test.results_b),
                "created_at": test.created_at.isoformat()
            }

        for test_id, test in self.completed_tests.items():
            all_tests[test_id] = {
                "test_id": test.test_id,
                "test_name": test.test_name,
                "status": test.status,
                "winner": test.winner,
                "sample_size": len(test.results_a) + len(test.results_b),
                "created_at": test.created_at.isoformat()
            }

        return all_tests
