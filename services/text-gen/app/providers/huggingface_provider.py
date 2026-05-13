"""
HuggingFace Provider
Open-source LLM provider with CPU-optimized loading
Supports: Llama 3, Phi-3, Mistral, etc.
"""

import asyncio
import torch
import logging
import time
from typing import Dict, Any, List
from transformers import (
    AutoTokenizer,
    AutoModelForCausalLM,
    BitsAndBytesConfig
)

from app.providers.base import (
    BaseLLMProvider,
    GenerationResult,
    ChatMessage
)
from app.core.exceptions import (
    ModelNotLoadedError,
    ModelNotFoundError,
    GenerationTimeoutError
)
from app.prompts import format_marketing_prompt, get_system_prompt

logger = logging.getLogger(__name__)

class HuggingFaceProvider(BaseLLMProvider):
    """
    Provider for HuggingFace open-source models

    Optimized for CPU-only deployment:
    - Uses 8-bit quantization to reduce memory
    - Lazy loading (loads models on-demand)
    - Model caching to avoid reloading
    - Multi-threading optimizations
    - Concurrency limiting (max 5 requests)
    - Timeout handling (30 seconds)

    Supports:
    - Phi-3-3.8B (3.8B parameters, fast)
    - Llama 3-8B (8B parameters, high quality)
    - Mistral 7B (7B parameters, balanced)
    """

    # Model mappings (name -> HuggingFace ID)
    MODEL_MAPPINGS = {
        "phi-3-3.8b": "microsoft/Phi-3-mini-4k-instruct",
        "phi-3-14b": "microsoft/Phi-3-medium-4k-instruct",
        "llama-3-8b": "meta-llama/Meta-Llama-3-8B-Instruct",
        "mistral-7b": "mistralai/Mistral-7B-Instruct-v0.2",
    }

    # Model specifications
    MODEL_SPECS = {
        "phi-3-3.8b": {
            "name": "Phi-3 Mini (3.8B)",
            "parameters": "3.8B",
            "context_length": 4096,
            "memory_required": "8GB RAM",
            "languages": ["FR", "EN", "ES", "DE", "IT"],
            "strengths": ["Fast", "Multilingual", "Reasoning"],
            "use_cases": ["Marketing copy", "Social media", "Emails"]
        },
        "llama-3-8b": {
            "name": "Llama 3 (8B)",
            "parameters": "8B",
            "context_length": 8192,
            "memory_required": "16GB RAM",
            "languages": ["FR", "EN", "ES", "DE", "IT"],
            "strengths": ["Quality", "Creativity", "Long text"],
            "use_cases": ["Articles", "Video scripts", "Documentation"]
        }
    }

    def __init__(self, cache_dir: str = "./models"):
        """
        Initialize HuggingFace provider

        Args:
            cache_dir: Directory to cache downloaded models
        """
        self.cache_dir = cache_dir
        self.loaded_models: Dict[str, Dict[str, Any]] = {}
        self.device = self._detect_device()
        # Concurrency limiter: max 5 parallel requests
        self._semaphore = asyncio.Semaphore(5)

        logger.info(f"HuggingFaceProvider initialized")
        logger.info(f"Device: {self.device}")
        logger.info(f"Cache dir: {self.cache_dir}")
        logger.info(f"Max concurrent requests: 5")

    def _detect_device(self) -> str:
        """
        Detect available device (GPU/CPU)

        For this project: CPU-only
        """
        if torch.cuda.is_available():
            device = "cuda"
            gpu_name = torch.cuda.get_device_name(0)
            logger.info(f"GPU detected: {gpu_name}")
        else:
            device = "cpu"
            logger.info("No GPU detected, using CPU (optimized)")

        return device

    async def initialize(self) -> None:
        """
        Initialize the provider

        Models are loaded lazily (on-demand) to save memory
        """
        logger.info("HuggingFaceProvider ready (models will be loaded on-demand)")
        logger.info(f"Supported models: {list(self.MODEL_MAPPINGS.keys())}")

    def _generate_sync(self, model_obj: Dict[str, Any], inputs: Dict[str, Any],
                       max_tokens: int, temperature: float, top_p: float):
        """
        Synchronous generation wrapper for thread pool execution
        """
        with torch.no_grad():
            return model_obj["model"].generate(
                **inputs,
                max_new_tokens=max_tokens,
                temperature=temperature,
                top_p=top_p,
                do_sample=True,
                pad_token_id=model_obj["tokenizer"].pad_token_id,
                eos_token_id=model_obj["tokenizer"].eos_token_id,
                use_cache=True,
            )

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
        Generate text with a HuggingFace model

        CPU-optimized with quantization and caching.
        Limited to 5 concurrent requests and 30 seconds timeout.
        """
        start_time = time.time()

        # Use semaphore to limit concurrent requests
        async with self._semaphore:
            active = 5 - self._semaphore._value
            logger.debug(f"Active concurrent requests: {active}")

            # Get language from kwargs
            language = kwargs.get('language', 'fr')
            
            # Format prompt with system instructions based on language
            formatted_prompt = format_marketing_prompt(prompt, language)

            # Validate prompt
            if not await self.validate_prompt(formatted_prompt):
                raise ValueError("Invalid prompt")

            # Check if model is supported
            if not self.supports_model(model):
                raise ModelNotFoundError(f"Model {model} not supported")

            # Load model if not already loaded
            if model not in self.loaded_models:
                await self._load_model(model)

            model_obj = self.loaded_models[model]

            # Tokenize
            try:
                inputs = model_obj["tokenizer"](
                    formatted_prompt,
                    return_tensors="pt",
                    truncation=True,
                    max_length=2048
                )

                # Move to device
                inputs = {k: v.to(model_obj["device"]) for k, v in inputs.items()}

                # Generate with timeout of 30 seconds
                try:
                    loop = asyncio.get_event_loop()
                    outputs = await asyncio.wait_for(
                        loop.run_in_executor(
                            None,
                            self._generate_sync,
                            model_obj, inputs, max_tokens, temperature, top_p
                        ),
                        timeout=30.0
                    )
                except asyncio.TimeoutError:
                    logger.error(f"Generation timeout after 30 seconds for model {model}")
                    raise GenerationTimeoutError(
                        f"Generation took too long (>30 seconds). Try reducing max_tokens.",
                        model
                    )

                # Decode
                generated_text = model_obj["tokenizer"].decode(
                    outputs[0],
                    skip_special_tokens=True
                )

                # Extract only the generated part (remove the prompt)
                generated_only = generated_text[len(formatted_prompt):].strip()

                generation_time = int((time.time() - start_time) * 1000)

                logger.info(f"Generated {len(outputs[0])} tokens in {generation_time}ms (language: {language})")

                return GenerationResult(
                    text=generated_only,
                    model=model,
                    provider="huggingface",
                    tokens_used=len(outputs[0]),
                    generation_time_ms=generation_time,
                    cache_hit=False
                )

            except GenerationTimeoutError:
                raise
            except Exception as e:
                logger.error(f"Generation failed: {e}")
                raise ModelNotLoadedError(f"Generation failed: {str(e)}", model)

    async def chat(
        self,
        messages: List[ChatMessage],
        model: str,
        **kwargs
    ) -> GenerationResult:
        """
        Conversational AI with chat history

        Formats messages into Llama 3 chat template
        """
        # Format messages for Llama 3
        prompt = self._format_chat_prompt(messages)

        return await self.generate(
            prompt=prompt,
            model=model,
            **kwargs
        )

    def _format_chat_prompt(self, messages: List[ChatMessage]) -> str:
        """
        Format chat messages into Llama 3 chat template

        Template format:
        <|start_header|>{role}<|end_header|>\n\n{content}<|eot_id|>
        """
        formatted = ""

        for msg in messages:
            if msg.role == "system":
                formatted += f"<|start_header|>system<|end_header|>\n\n{msg.content}<|eot_id|>"
            elif msg.role == "user":
                formatted += f"<|start_header|>user<|end_header|>\n\n{msg.content}<|eot_id|>"
            elif msg.role == "assistant":
                formatted += f"<|start_header|>assistant<|end_header|>\n\n{msg.content}<|eot_id|>"

        # Add prompt for assistant's response
        formatted += "<|start_header|>assistant<|end_header|>\n\n"

        return formatted

    async def _load_model(self, model_id: str) -> None:
        """
        Load a HuggingFace model with CPU optimizations

        Strategy:
        - Uses 8-bit quantization (2x memory reduction)
        - Loads model lazily (on-demand)
        - Caches loaded model in memory
        - Sets appropriate pad_token
        """
        if model_id in self.loaded_models:
            return

        logger.info(f"Loading model: {model_id}")
        load_start = time.time()

        # Get HuggingFace model ID
        hf_model_id = self.MODEL_MAPPINGS.get(model_id)
        if not hf_model_id:
            raise ModelNotFoundError(f"Unknown model: {model_id}")

        try:
            # Load tokenizer
            tokenizer = AutoTokenizer.from_pretrained(
                hf_model_id,
                cache_dir=self.cache_dir,
                trust_remote_code=True,
                local_files_only=True,
            )

            # Set pad_token if not set
            if tokenizer.pad_token is None:
                tokenizer.pad_token = tokenizer.eos_token

            # Load model with CPU optimizations
            model = AutoModelForCausalLM.from_pretrained(
                hf_model_id,
                cache_dir=self.cache_dir,
                torch_dtype=torch.float32,
                load_in_8bit=False,
                device_map="cpu",
                trust_remote_code=True,
                low_cpu_mem_usage=True,
                local_files_only=True,
            )

            # Move to device if CPU
            if self.device == "cpu":
                model = model.to(self.device)

            # Cache the model
            self.loaded_models[model_id] = {
                "model": model,
                "tokenizer": tokenizer,
                "device": self.device,
                "name": model_id
            }

            load_time = int((time.time() - load_start) * 1000)
            logger.info(f"Model {model_id} loaded successfully in {load_time}ms")

            # Check if we have too many models cached
            if len(self.loaded_models) > 2:  # Max 2 models in memory
                self._unload_oldest_model()

        except Exception as e:
            logger.error(f"Failed to load model {model_id}: {e}")
            raise ModelNotLoadedError(f"Failed to load {model_id}: {str(e)}", model_id)

    def _unload_oldest_model(self) -> None:
        """
        Unload the oldest model to free memory
        """
        if not self.loaded_models:
            return

        # Get first model (FIFO)
        oldest_model = list(self.loaded_models.keys())[0]

        logger.info(f"Unloading model: {oldest_model}")
        del self.loaded_models[oldest_model]

        # Force garbage collection
        import gc
        gc.collect()

    def supports_model(self, model: str) -> bool:
        """Check if model is supported"""
        return model in self.MODEL_MAPPINGS

    async def health_check(self) -> bool:
        """
        Check if provider is healthy

        Tests by loading a lightweight model
        """
        try:
            # Try to load the lightest model
            test_model = "phi-3-3.8b"
            if test_model not in self.loaded_models:
                await self._load_model(test_model)

            return True

        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return False

    async def get_model_info(self, model: str) -> Dict[str, Any]:
        """Get model specifications"""
        return self.MODEL_SPECS.get(model, {})

    async def get_available_models(self) -> List[str]:
        """Get list of available models"""
        return list(self.MODEL_MAPPINGS.keys())

#MODEL_MAPPINGS = {
    #"mon-nouveau-modele": "organisation/Nouveau-Modele",
#}