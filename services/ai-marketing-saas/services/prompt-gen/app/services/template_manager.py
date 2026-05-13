"""
Template Manager Service
Gestion des templates de prompts marketing
"""

import json
import logging
from typing import Dict, Any, List, Optional
from pathlib import Path

logger = logging.getLogger(__name__)


class TemplateManager:
    """
    Service de gestion des templates de prompts

    Responsabilités :
    - Charger les templates depuis fichiers
    - Gérer les versions de templates
    - Retourner les templates par catégorie
    - Valider les templates
    """

    def __init__(self, templates_dir: str = "./templates"):
        self.templates_dir = Path(templates_dir)
        self.templates_dir.mkdir(parents=True, exist_ok=True)

        self.templates: Dict[str, Dict[str, Any]] = {}
        self.categories: List[str] = []

        logger.info("TemplateManager initialized")

    async def load_templates(self) -> None:
        """Charge tous les templates depuis les fichiers"""
        try:
            # Chercher tous les fichiers JSON dans templates/
            template_files = list(self.templates_dir.glob("**/*.json"))

            for template_file in template_files:
                try:
                    with open(template_file, 'r', encoding='utf-8') as f:
                        template = json.load(f)

                        template_id = template.get("template_id")
                        if template_id:
                            self.templates[template_id] = template

                            # Ajouter la catégorie si pas présente
                            category = template.get("category", "general")
                            if category not in self.categories:
                                self.categories.append(category)

                except Exception as e:
                    logger.error(f"Failed to load template {template_file}: {e}")

            logger.info(f"Loaded {len(self.templates)} templates in {len(self.categories)} categories")

        except Exception as e:
            logger.error(f"Failed to load templates: {e}")

    async def get_template(self, template_id: str) -> Optional[Dict[str, Any]]:
        """Retourne un template par son ID"""
        return self.templates.get(template_id)

    async def get_templates_by_category(self, category: str) -> List[Dict[str, Any]]:
        """Retourne tous les templates d'une catégorie"""
        return [
            template for template in self.templates.values()
            if template.get("category") == category
        ]

    async def get_all_categories(self) -> List[str]:
        """Retourne toutes les catégories disponibles"""
        return self.categories

    async def generate_from_template(
        self,
        template_id: str,
        parameters: Dict[str, Any]
    ) -> Optional[str]:
        """
        Génère un prompt depuis un template

        Args:
            template_id: ID du template
            parameters: Paramètres pour remplir le template

        Returns:
            Prompt généré ou None si template non trouvé
        """
        template = await self.get_template(template_id)
        if not template:
            logger.error(f"Template {template_id} not found")
            return None

        try:
            # Remplacer les placeholders dans le template
            prompt_template = template.get("prompt_template", "")

            # Remplacer les paramètres
            generated_prompt = prompt_template
            for key, value in parameters.items():
                placeholder = f"{{{key}}}"
                generated_prompt = generated_prompt.replace(placeholder, str(value))

            return generated_prompt

        except Exception as e:
            logger.error(f"Failed to generate from template {template_id}: {e}")
            return None

    async def add_template(self, template: Dict[str, Any]) -> str:
        """
        Ajoute un nouveau template

        Returns:
            ID du template créé
        """
        template_id = template.get("template_id") or f"template_{int(time.time())}"

        template["template_id"] = template_id
        self.templates[template_id] = template

        # Sauvegarder dans un fichier
        category = template.get("category", "general")
        category_dir = self.templates_dir / category
        category_dir.mkdir(parents=True, exist_ok=True)

        template_file = category_dir / f"{template_id}.json"
        with open(template_file, 'w', encoding='utf-8') as f:
            json.dump(template, f, indent=2, ensure_ascii=False)

        logger.info(f"Template {template_id} added successfully")

        return template_id

    async def get_template_info(self, template_id: str) -> Optional[Dict[str, Any]]:
        """Retourne les informations d'un template"""
        template = await self.get_template(template_id)
        if not template:
            return None

        return {
            "template_id": template.get("template_id"),
            "name": template.get("name"),
            "category": template.get("category"),
            "description": template.get("description"),
            "parameters": template.get("parameters", []),
            "best_practices": template.get("best_practices", []),
            "use_cases": template.get("use_cases", [])
        }
