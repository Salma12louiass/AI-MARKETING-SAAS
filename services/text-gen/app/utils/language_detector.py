"""
Language Detection Utility
Detects language from text input for automatic language switching
"""

import logging
from typing import Optional
from langdetect import detect, DetectorFactory
from langdetect.lang_detect_exception import LangDetectException

# Fix seed for consistent results
DetectorFactory.seed = 0

logger = logging.getLogger(__name__)

# Mapping des codes langdetect vers nos codes
LANGUAGE_MAP = {
    'fr': 'fr',  # Français
    'en': 'en',  # English
    'es': 'es',  # Español
    'de': 'de',  # Deutsch
    'it': 'it',  # Italiano
    'pt': 'pt',  # Português
    'nl': 'nl',  # Nederlands
}

# Langues supportées par le service
SUPPORTED_LANGUAGES = ['fr', 'en', 'es', 'de', 'it', 'pt', 'nl']

# Langue par défaut si détection échoue
DEFAULT_LANGUAGE = 'fr'


def detect_language(text: str) -> str:
    """
    Detect language from text input.
    
    Args:
        text: Input text to analyze (minimum 3 characters recommended)
        
    Returns:
        Language code (fr, en, es, de, it, pt, nl) or default 'fr'
    """
    if not text or len(text.strip()) < 3:
        logger.debug(f"Text too short for language detection: '{text}'")
        return DEFAULT_LANGUAGE
    
    try:
        detected = detect(text)
        logger.debug(f"Language detected: {detected} for text: '{text[:50]}...'")
        
        # Map to supported language
        language = LANGUAGE_MAP.get(detected, DEFAULT_LANGUAGE)
        
        if language not in SUPPORTED_LANGUAGES:
            logger.warning(f"Detected language '{detected}' not supported, falling back to '{DEFAULT_LANGUAGE}'")
            return DEFAULT_LANGUAGE
        
        return language
        
    except LangDetectException as e:
        logger.warning(f"Language detection failed: {e}, using default '{DEFAULT_LANGUAGE}'")
        return DEFAULT_LANGUAGE
    except Exception as e:
        logger.error(f"Unexpected error in language detection: {e}")
        return DEFAULT_LANGUAGE


def get_supported_languages() -> list:
    """Return list of supported language codes"""
    return SUPPORTED_LANGUAGES.copy()