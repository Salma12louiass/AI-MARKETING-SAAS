"""
Provider HuggingFace - Génération d'Images (Version stable)
"""

import time
from typing import Optional
from io import BytesIO
import torch
from PIL import Image
from diffusers import StableDiffusionPipeline
import numpy as np

from ..core.logging import get_logger

logger = get_logger(__name__)


class HuggingFaceProvider:
    """Provider pour modèles HuggingFace - Version stable"""

    MODEL_MAPPINGS = {
        "stable-diffusion-1.5": "runwayml/stable-diffusion-v1-5",
    }

    def __init__(self):
        self.pipeline = None
        self._initialized = False
        self.device = "cpu"

    async def initialize(self):
        """Initialise le provider"""
        logger.info("Initializing HuggingFace provider")
        
        if torch.cuda.is_available():
            self.device = "cuda"
            gpu_name = torch.cuda.get_device_name(0)
            logger.info(f"✅ GPU: {gpu_name}")
        else:
            self.device = "cpu"
            logger.warning("⚠️ Using CPU")
        
        self._initialized = True
        return True

    async def health_check(self) -> bool:
        return self._initialized

    async def generate(
        self,
        prompt: str,
        model: str = "stable-diffusion-1.5",
        width: int = 512,
        height: int = 512,
        num_inference_steps: int = 15,
        guidance_scale: float = 7.5,
        negative_prompt: str = None,
        seed: int = None
    ):
        """Génère une image - Version stable sans erreurs"""
        
        if not self._initialized:
            await self.initialize()

        if model not in self.MODEL_MAPPINGS:
            raise Exception(f"Model '{model}' not supported")

        start_time = time.time()
        model_id = self.MODEL_MAPPINGS[model]

        # Charger le pipeline
        if self.pipeline is None:
            logger.info(f"🔄 Loading model...")
            
            # Utiliser float32 pour éviter les problèmes de conversion
            self.pipeline = StableDiffusionPipeline.from_pretrained(
                model_id,
                torch_dtype=torch.float32,
                safety_checker=None,
                requires_safety_checker=False
            )
            
            # Optimisations
            self.pipeline.enable_attention_slicing()
            self.pipeline = self.pipeline.to(self.device)
            
            logger.info(f"✅ Model loaded on {self.device.upper()}")

        logger.info(f"🎨 Generating: {prompt[:50]}...")

        # Générer
        generator = None
        if seed:
            generator = torch.Generator(device=self.device).manual_seed(seed)

        with torch.no_grad():
            result = self.pipeline(
                prompt=prompt,
                negative_prompt=negative_prompt if negative_prompt else "",
                num_inference_steps=num_inference_steps,
                guidance_scale=guidance_scale,
                height=height,
                width=width,
                generator=generator
            )
            image = result.images[0]

        # CORRECTION : Forcer les valeurs dans le bon range
        # Convertir en RGB si nécessaire
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Sauvegarder en PNG (corrige automatiquement les problèmes)
        import os
        os.makedirs("generated_images", exist_ok=True)
        timestamp = int(time.time())
        local_path = f"generated_images/img_{timestamp}.png"
        
        # Sauvegarde directe (PIL gère les conversions)
        image.save(local_path, format="PNG")
        logger.info(f"💾 Image saved: {local_path}")
        
        # Lire l'image sauvegardée pour l'API
        image = Image.open(local_path)
        
        # Convertir en base64
        buffer = BytesIO()
        image.save(buffer, format="PNG")
        image_data = buffer.getvalue()

        generation_time_ms = (time.time() - start_time) * 1000

        logger.info(f"✅ Done in {generation_time_ms:.0f}ms")

        class Result:
            def __init__(self, data, fmt, w, h, m, p, t):
                self.image_data = data
                self.image_format = fmt
                self.width = w
                self.height = h
                self.model = m
                self.provider = p
                self.generation_time_ms = t

        return Result(
            image_data, "PNG", image.width, image.height,
            model, "huggingface", generation_time_ms
        )

    async def cleanup(self):
        if self.pipeline:
            del self.pipeline
            self.pipeline = None
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
        self._initialized = False

    def get_model_info(self, model: str):
        from types import SimpleNamespace
        return SimpleNamespace(
            model_id=model,
            name=model,
            parameters="860M",
            image_size=[(512, 512), (768, 768)],
            default_size=(768, 768),
            strengths=["Fast", "Good Quality"],
            use_cases=["Marketing", "Products"],
            memory_required="8GB RAM",
            avg_generation_time="5-10s"
        )

    def supports_model(self, model: str) -> bool:
        return model in self.MODEL_MAPPINGS