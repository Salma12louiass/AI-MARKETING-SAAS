"""
Amélioration des prompts multilingues
"""

import re
from typing import Tuple
from langdetect import detect
from ..core.logging import get_logger

logger = get_logger(__name__)

# Promoteurs de qualité par langue
QUALITY_KEYWORDS = {
    "fr": {
        "prefix": "haute qualité, professionnel, détaillé, 4k, net",
        "suffix": "éclairage professionnel, fond propre, image claire"
    },
    "en": {
        "prefix": "high quality, professional, detailed, 4k, sharp",
        "suffix": "professional lighting, clean background, clear image"
    },
    "es": {
        "prefix": "alta calidad, profesional, detallado, 4k, nítido",
        "suffix": "iluminación profesional, fondo limpio, imagen clara"
    },
    "de": {
        "prefix": "hohe Qualität, professionell, detailliert, 4k, scharf",
        "suffix": "professionelle Beleuchtung, sauberer Hintergrund, klares Bild"
    },
    "it": {
        "prefix": "alta qualità, professionale, dettagliato, 4k, nitido",
        "suffix": "illuminazione professionale, sfondo pulito, immagine chiara"
    },
    "pt": {
        "prefix": "alta qualidade, profissional, detalhado, 4k, nítido",
        "suffix": "iluminação profissional, fundo limpo, imagem clara"
    },
    "nl": {
        "prefix": "hoge kwaliteit, professioneel, gedetailleerd, 4k, scherp",
        "suffix": "professionele verlichting, schone achtergrond, heldere afbeelding"
    }
}

# Mots-clés marketing par langue
MARKETING_KEYWORDS = {
    "fr": ["marketing", "produit", "professionnel", "élégant", "moderne"],
    "en": ["marketing", "product", "professional", "elegant", "modern"],
    "es": ["marketing", "producto", "profesional", "elegante", "moderno"],
    "de": ["Marketing", "Produkt", "professionell", "elegant", "modern"],
    "it": ["marketing", "prodotto", "professionale", "elegante", "moderno"],
    "pt": ["marketing", "produto", "profissional", "elegante", "moderno"],
    "nl": ["marketing", "product", "professioneel", "elegant", "modern"]
}


class PromptEnhancer:
    """Améliore les prompts selon la langue"""
    
    @staticmethod
    def detect_language(prompt: str) -> str:
        """Détecte la langue du prompt"""
        try:
            # Nettoyer le prompt
            clean_prompt = re.sub(r'[^\w\s]', '', prompt)
            if len(clean_prompt.strip()) < 10:
                return "en"  # Default to English if too short
            
            lang = detect(clean_prompt)
            # Mapping des codes de langue
            lang_map = {
                'fr': 'fr', 'en': 'en', 'es': 'es', 'de': 'de',
                'it': 'it', 'pt': 'pt', 'nl': 'nl'
            }
            return lang_map.get(lang, 'en')
        except Exception as e:
            logger.warning(f"Language detection failed: {e}, defaulting to 'en'")
            return "en"
    
    @staticmethod
    def enhance_prompt(prompt: str, language: str = "auto", is_marketing: bool = False) -> Tuple[str, str]:
        """
        Améliore le prompt
        
        Args:
            prompt: Prompt original
            language: Langue (auto, fr, en, etc.)
            is_marketing: Si c'est pour du marketing
            
        Returns:
            Tuple (prompt_amélioré, langue_utilisée)
        """
        # Détecter la langue
        if language == "auto":
            used_lang = PromptEnhancer.detect_language(prompt)
        else:
            used_lang = language
        
        # Obtenir les mot-clés pour la langue
        quality = QUALITY_KEYWORDS.get(used_lang, QUALITY_KEYWORDS["en"])
        marketing = MARKETING_KEYWORDS.get(used_lang, MARKETING_KEYWORDS["en"])
        
        # Construire le prompt amélioré
        enhanced = prompt.strip()
        
        # Ajouter les mots-clés marketing si nécessaire
        if is_marketing:
            # Vérifier si les mots-clés ne sont pas déjà présents
            missing_keywords = [kw for kw in marketing if kw.lower() not in enhanced.lower()]
            if missing_keywords:
                enhanced = f"{enhanced}, {', '.join(missing_keywords)}"
        
        # Ajouter les mots-clés de qualité
        enhanced = f"{quality['prefix']}, {enhanced}, {quality['suffix']}"
        
        # Nettoyer les doublons
        enhanced = re.sub(r'\s+', ' ', enhanced)
        
        logger.debug(f"Enhanced prompt: {enhanced[:100]}...")
        
        return enhanced, used_lang


# Instance unique pour une utilisation facile
prompt_enhancer = PromptEnhancer()