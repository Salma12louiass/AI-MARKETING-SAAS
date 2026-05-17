# app/utils/language_detection.py (À CRÉER)

from langdetect import detect, DetectorFactory
DetectorFactory.seed = 0

class LanguageDetector:
    SUPPORTED_LANGUAGES = {
        'fr': 'French',
        'en': 'English', 
        'es': 'Spanish',
        'de': 'German',
        'it': 'Italian',
        'pt': 'Portuguese',
        'nl': 'Dutch'
    }
    
    @classmethod
    def detect(cls, text: str) -> str:
        """Détecte la langue du texte"""
        try:
            lang_code = detect(text)
            if lang_code in cls.SUPPORTED_LANGUAGES:
                return lang_code
            return 'en'  # Fallback anglais
        except:
            return 'en'
    
    @classmethod
    def improve_prompt(cls, prompt: str, target_lang: str = 'en') -> str:
        """Améliore le prompt selon la langue (à connecter à LLM)"""
        # TODO: Appeler le service text-gen pour amélioration
        return prompt