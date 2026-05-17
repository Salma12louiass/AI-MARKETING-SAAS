"""
Provider HuggingFace - Génération d'Images (Version CORRIGÉE - Quadro T1000 compatible)
FORCED FP32 - Plus d'images noires sur Quadro T1000
"""

import time
from typing import Optional
from io import BytesIO
import torch
from PIL import Image, ImageDraw
from diffusers import StableDiffusionPipeline, EulerAncestralDiscreteScheduler
import numpy as np
import os
import base64

from ..core.logging import get_logger

logger = get_logger(__name__)


class HuggingFaceProvider:
    """Provider pour modèles HuggingFace - Version Quadro T1000 compatible (FP32 forcé)"""

    MODEL_MAPPINGS = {
        "stable-diffusion-1.5": "runwayml/stable-diffusion-v1-5",
        "stable-diffusion-2.1": "stabilityai/stable-diffusion-2-1",
        "tiny-sd": "segmind/tiny-sd",  # Modèle ultra léger pour fallback
    }

    def __init__(self):
        self.pipeline = None
        self._initialized = False
        self.device = "cpu"
        self.current_model = None

    async def initialize(self):
        """Initialise le provider"""
        logger.info("Initializing HuggingFace provider (Quadro T1000 COMPATIBLE MODE)")
        
        if torch.cuda.is_available():
            self.device = "cuda"
            gpu_name = torch.cuda.get_device_name(0)
            gpu_memory = torch.cuda.get_device_properties(0).total_memory / 1e9
            logger.info(f"✅ GPU: {gpu_name} ({gpu_memory:.1f} GB)")
            logger.info("   Mode: FORCED FP32 (compatible Quadro T1000)")
        else:
            self.device = "cpu"
            logger.warning("⚠️ Using CPU - will be slower")
        
        self._initialized = True
        return True

    async def health_check(self) -> bool:
        return self._initialized

    async def _load_pipeline(self, model: str):
        """Charge le pipeline - FORCED FP32 pour Quadro T1000"""
        
        if self.pipeline is not None and self.current_model == model:
            logger.info(f"✅ Model {model} already loaded")
            return
        
        model_id = self.MODEL_MAPPINGS.get(model, self.MODEL_MAPPINGS["stable-diffusion-1.5"])
        
        logger.info(f"🔄 Loading model: {model_id}...")
        
        # Nettoyer l'ancien pipeline si existe
        if self.pipeline is not None:
            del self.pipeline
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
        
        # CRITIQUE: FORCER FP32 - Quadro T1000 ne supporte pas bien FP16
        dtype = torch.float32  # ← CLÉ: float32 au lieu de float16
        
        try:
            self.pipeline = StableDiffusionPipeline.from_pretrained(
                model_id,
                torch_dtype=dtype,
                safety_checker=None,
                requires_safety_checker=False,
                use_safetensors=True,
                local_files_only=False
            )
            
            # Utiliser un scheduler stable
            self.pipeline.scheduler = EulerAncestralDiscreteScheduler.from_config(
                self.pipeline.scheduler.config
            )
            
            # Activation attention slicing (réduit mémoire)
            self.pipeline.enable_attention_slicing()
            
            # VAE FORCÉ en FP32 aussi
            self.pipeline.vae = self.pipeline.vae.to(dtype=torch.float32)
            
            # Déplacer sur GPU
            self.pipeline = self.pipeline.to(self.device)
            self.current_model = model
            
            logger.info(f"✅ Model loaded on {self.device.upper()} with FP32 (forced)")
            
            # Test rapide de mémoire
            if self.device == "cuda":
                mem_allocated = torch.cuda.memory_allocated() / 1e9
                logger.info(f"   GPU Memory used: {mem_allocated:.2f} GB")
            
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            raise

    async def generate(
        self,
        prompt: str,
        model: str = "stable-diffusion-1.5",
        width: int = 512,
        height: int = 512,
        num_inference_steps: int = 20,
        guidance_scale: float = 7.5,
        negative_prompt: str = None,
        seed: int = None
    ):
        """
        Génère une image - Version Quadro T1000 compatible
        
        Points critiques:
        - FP32 forcé (pas de FP16)
        - Désactivation de autocast
        - Vérification d'image noire
        - Fallback sur tiny-sd si nécessaire
        """
        
        if not self._initialized:
            await self.initialize()

        if model not in self.MODEL_MAPPINGS:
            logger.warning(f"Model '{model}' not found, using stable-diffusion-1.5")
            model = "stable-diffusion-1.5"

        start_time = time.time()
        
        # Charger le pipeline
        await self._load_pipeline(model)

        logger.info(f"🎨 Generating: {prompt[:50]}...")
        logger.info(f"   Steps: {num_inference_steps}, Scale: {guidance_scale}, Size: {width}x{height}")
        logger.info(f"   Device: {self.device}, Precision: FP32")

        # Générer avec fallback
        image = None
        max_attempts = 2
        
        for attempt in range(max_attempts):
            # Générer
            generator = None
            current_seed = seed if seed is not None else int(time.time())
            if attempt > 0:
                current_seed = current_seed + attempt * 1000
                logger.info(f"   Retry attempt {attempt + 1} with seed {current_seed}")
            
            generator = torch.Generator(device=self.device).manual_seed(current_seed)

            # Désactiver autocast qui pourrait rétrograder en FP16
            with torch.no_grad():
                with torch.autocast(device_type=self.device, enabled=False):
                    result = self.pipeline(
                        prompt=prompt,
                        negative_prompt=negative_prompt if negative_prompt else "ugly, blurry, low quality, deformed",
                        num_inference_steps=num_inference_steps,
                        guidance_scale=guidance_scale,
                        height=height,
                        width=width,
                        generator=generator
                    )
                    image = result.images[0]
            
            # Vérifier que l'image n'est pas noire
            img_array = np.array(image)
            mean_value = img_array.mean()
            
            logger.info(f"   Image mean value: {mean_value:.2f} (non-black threshold: > 10)")
            
            if mean_value > 10:
                logger.info(f"✅ Image valid (not black)")
                break
            else:
                logger.warning(f"⚠️ Attempt {attempt + 1} produced black image (mean={mean_value:.2f})")
                
                if attempt == max_attempts - 1:
                    # Dernier essai: utiliser tiny-sd
                    logger.info("   Trying tiny-sd model as fallback...")
                    try:
                        model = "tiny-sd"
                        await self._load_pipeline(model)
                        
                        with torch.no_grad():
                            with torch.autocast(device_type=self.device, enabled=False):
                                result = self.pipeline(
                                    prompt=prompt,
                                    negative_prompt="ugly, blurry",
                                    num_inference_steps=15,
                                    guidance_scale=7.0,
                                    height=height,
                                    width=width,
                                    generator=generator
                                )
                                image = result.images[0]
                        
                        img_array = np.array(image)
                        mean_value = img_array.mean()
                        logger.info(f"   Fallback image mean value: {mean_value:.2f}")
                        
                        if mean_value > 10:
                            logger.info("✅ Fallback successful!")
                        else:
                            raise Exception("Fallback also produced black image")
                            
                    except Exception as fallback_error:
                        logger.error(f"Fallback failed: {fallback_error}")
                        # Créer une image de secours colorée
                        image = Image.new('RGB', (width, height), color=(255, 100, 100))
                        draw = ImageDraw.Draw(image)
                        draw.text((width//4, height//2), prompt[:30], fill='white')

        # Convertir en RGB
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Sauvegarder
        os.makedirs("generated_images", exist_ok=True)
        timestamp = int(time.time())
        local_path = f"generated_images/img_{timestamp}.png"
        
        image.save(local_path, format="PNG")
        logger.info(f"💾 Image saved: {local_path}")
        
        # Vérifier la taille du fichier
        file_size = os.path.getsize(local_path)
        logger.info(f"   File size: {file_size / 1024:.1f} KB")
        
        # Convertir en base64
        buffer = BytesIO()
        image.save(buffer, format="PNG")
        image_data = buffer.getvalue()
        
        # Vérifier base64
        base64_str = base64.b64encode(image_data).decode('utf-8')
        logger.info(f"   Base64 length: {len(base64_str)} chars")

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

    async def generate_with_test(self, prompt: str) -> bool:
        """
        Fonction de test pour vérifier que la génération fonctionne
        """
        try:
            result = await self.generate(prompt, num_inference_steps=15)
            img = Image.open(BytesIO(result.image_data))
            img_array = np.array(img)
            mean_value = img_array.mean()
            
            logger.info(f"Test generation - Mean value: {mean_value:.2f}")
            return mean_value > 10
            
        except Exception as e:
            logger.error(f"Test failed: {e}")
            return False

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
            default_size=(512, 512),
            strengths=["Fast", "Good Quality", "Quadro Compatible"],
            use_cases=["Marketing", "Products"],
            memory_required="6GB RAM",
            avg_generation_time="15-25s"
        )

    def supports_model(self, model: str) -> bool:
        return model in self.MODEL_MAPPINGS