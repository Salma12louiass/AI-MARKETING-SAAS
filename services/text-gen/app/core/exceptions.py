"""
Custom exceptions for the Text Generation Service
"""

class TextGenerationException(Exception):
    """Base exception for text generation service"""
    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class ModelNotFoundError(TextGenerationException):
    """Raised when model is not found"""
    def __init__(self, message: str, model_name: str = None):
        super().__init__(message, status_code=404)
        self.model_name = model_name


class ModelNotLoadedError(TextGenerationException):
    """Raised when model fails to load"""
    def __init__(self, message: str, model_name: str = None):
        super().__init__(message, status_code=503)
        self.model_name = model_name


class GenerationTimeoutError(TextGenerationException):
    """Raised when generation takes too long"""
    def __init__(self, message: str, model: str = None):
        super().__init__(message, status_code=504)
        self.model = model


class RateLimitExceededError(TextGenerationException):
    """Raised when rate limit is exceeded"""
    def __init__(self, message: str, limit: int = 5):
        super().__init__(message, status_code=429)
        self.limit = limit


class ModelNotSupportedError(TextGenerationException):
    """Raised when model is not supported"""
    def __init__(self, message: str, model: str = None):
        super().__init__(message, status_code=400)
        self.model = model


class CacheError(TextGenerationException):
    """Raised when cache operation fails"""
    def __init__(self, message: str, operation: str = None):
        super().__init__(message, status_code=500)
        self.operation = operation