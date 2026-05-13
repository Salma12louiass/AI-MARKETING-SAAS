"""
Base LLM Provider Interface
Abstract interface for all LLM providers (Strategy Pattern)
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime

@dataclass
class GenerationResult:
    """
    Standardized result for text generation

    This class ensures all providers return results in the same format,
    making it easy to swap providers without changing the rest of the code.
    """

    # Generated content
    text: str

    # Metadata
    model: str
    provider: str
    tokens_used: int
    generation_time_ms: int

    # Cache information
    cache_hit: bool = False

    # Additional metadata (optional)
    metadata: Dict[str, Any] = field(default_factory=dict)

    # Timestamp
    timestamp: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return {
            "text": self.text,
            "model": self.model,
            "provider": self.provider,
            "tokens_used": self.tokens_used,
            "generation_time_ms": self.generation_time_ms,
            "cache_hit": self.cache_hit,
            "metadata": self.metadata,
            "timestamp": self.timestamp.isoformat()
        }

@dataclass
class ChatMessage:
    """
    Chat message for conversational AI

    Supports standard chat roles:
    - system: System instructions
    - user: User input
    - assistant: AI response
    """

    role: str  # "system", "user", "assistant"
    content: str

    def to_dict(self) -> Dict[str, str]:
        """Convert to dictionary for API calls"""
        return {
            "role": self.role,
            "content": self.content
        }

class BaseLLMProvider(ABC):
    """
    Abstract base class for all LLM providers

    This interface defines the contract that all LLM providers must follow.
    It enables the Strategy Pattern, making it easy to:
    - Swap between different models (Llama 3, Phi-3, etc.)
    - Add new providers (OpenAI, Anthropic, Google, etc.)
    - Maintain consistent behavior across all providers

    Usage:
        # Create a provider instance
        provider = HuggingFaceProvider()

        # Generate text
        result = await provider.generate(
            prompt="Generate marketing copy for shoes",
            model="phi-3-3.8b",
            max_tokens=500
        )

        # The result is always a GenerationResult, regardless of provider
        print(result.text)
    """

    @abstractmethod
    async def initialize(self) -> None:
        """
        Initialize the provider

        This method is called when the service starts.
        Load any necessary resources, models, or configurations.

        Example:
            - Download models for HuggingFace provider
            - Setup API clients for OpenAI provider
            - Initialize connections
        """
        pass

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        model: str,
        max_tokens: int = 500,
        temperature: float = 0.7,
        top_p: float = 0.9,
        **kwargs
    ) -> GenerationResult:
        """
        Generate text from a prompt

        Args:
            prompt: Input text prompt
            model: Model identifier (e.g., "phi-3-3.8b", "llama-3-8b")
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature (0.0 - 1.0)
            top_p: Nucleus sampling parameter (0.0 - 1.0)
            **kwargs: Additional provider-specific parameters

        Returns:
            GenerationResult with the generated text and metadata

        Raises:
            ModelNotLoadedError: If model fails to load
            GenerationTimeoutError: If generation takes too long
            TextGenerationException: For other generation errors

        Example:
            result = await provider.generate(
                prompt="Write a marketing email for summer sale",
                model="phi-3-3.8b",
                max_tokens=500,
                temperature=0.8
            )

            print(result.text)
            print(f"Generated {result.tokens_used} tokens in {result.generation_time_ms}ms")
        """
        pass

    @abstractmethod
    async def chat(
        self,
        messages: List[ChatMessage],
        model: str,
        **kwargs
    ) -> GenerationResult:
        """
        Conversational AI with chat history

        Args:
            messages: List of chat messages (conversation history)
            model: Model identifier
            **kwargs: Additional provider-specific parameters

        Returns:
            GenerationResult with the assistant's response

        Example:
            messages = [
                ChatMessage(role="system", content="You are a marketing assistant"),
                ChatMessage(role="user", content="What's a good slogan for a shoe brand?"),
                ChatMessage(role="assistant", content='"Step into Comfort"'),
                ChatMessage(role="user", content="Can you make it catchier?")
            ]

            result = await provider.chat(messages=messages, model="phi-3-3.8b")
            print(result.text)
        """
        pass

    @abstractmethod
    def supports_model(self, model: str) -> bool:
        """
        Check if this provider supports a given model

        Args:
            model: Model identifier

        Returns:
            True if the model is supported, False otherwise

        Example:
            if provider.supports_model("phi-3-3.8b"):
                # Use this provider
            else:
                # Try another provider
        """
        pass

    @abstractmethod
    async def health_check(self) -> bool:
        """
        Check if the provider is healthy and functional

        Returns:
            True if the provider is working, False otherwise

        Example:
            is_healthy = await provider.health_check()
            if not is_healthy:
                logger.warning("Provider is unhealthy, using fallback")
        """
        pass

    @abstractmethod
    async def get_model_info(self, model: str) -> Dict[str, Any]:
        """
        Get information about a specific model

        Args:
            model: Model identifier

        Returns:
            Dictionary with model information:
            {
                "name": "Phi-3 Mini",
                "parameters": "3.8B",
                "context_length": 4096,
                "languages": ["FR", "EN", "ES", "DE", "IT"],
                "strengths": ["Fast", "Multilingual"],
                "use_cases": ["Marketing", "Social Media"]
            }

        Example:
            info = await provider.get_model_info("phi-3-3.8b")
            print(f"Model: {info['name']}")
            print(f"Parameters: {info['parameters']}")
        """
        pass

    async def get_available_models(self) -> List[str]:
        """
        Get list of all models supported by this provider

        Returns:
            List of model identifiers

        Example:
            models = await provider.get_available_models()
            for model in models:
                print(f"Available: {model}")
        """
        # Default implementation - can be overridden
        return []

    async def validate_prompt(self, prompt: str) -> bool:
        """
        Validate a prompt before generation

        Args:
            prompt: Prompt to validate

        Returns:
            True if valid, False otherwise

        Default implementation checks for:
        - Empty prompt
        - Too long prompt
        - Invalid characters

        Can be overridden by providers for specific validation
        """
        if not prompt or not prompt.strip():
            return False

        if len(prompt) > 10000:  # Max 10K characters
            return False

        return True
