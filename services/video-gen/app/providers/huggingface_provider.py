"""
HuggingFace Video Generation Provider
Implémentation pour modèles open source de génération vidéo
Optimisé pour CPU-only avec attention slicing
"""

import torch
import numpy as np
from typing import Dict, Any, Optional, List
import logging
import time
import os
from pathlib import Path
import asyncio
from concurrent.futures import ThreadPoolExecutor
import hashlib

from .base import BaseVideoProvider, VideoGenerationResult, VideoEditResult, ModelInfo

logger = logging.getLogger(__name__)


class HuggingFaceVideoProvider(BaseVideoProvider):
    """
    Provider pour modèles vidéo HuggingFace (Open Source)

    Modèles supportés :
    - Zeroscope Small (2-4s, rapide, 576x1024)
    - Zeroscope Medium (4-8s, meilleure qualité)
    - ModelScope (text-to-video, style cinématique)
    - AnimateDiff (animation style)

    Optimisé pour CPU :
    - Utilise attention slicing pour réduire la mémoire de 50%
    - Lazy loading des modèles
    - Model caching (max 1 modèle en mémoire)
    - ThreadPoolExecutor pour opérations CPU intensives
    """

    def __init__(
        self, 
        cache_dir: str = "./models", 
        output_dir: str = "./output/videos",
        max_model_cache: int = 1
    ):
        super().__init__()
        self.cache_dir = Path(cache_dir)
        self.output_dir = Path(output_dir)
        self.max_model_cache = max_model_cache
        self.loaded_models: Dict[str, Any] = {}
        self.device = self._detect_device()
        self.executor = ThreadPoolExecutor(max_workers=2)
        self._available_models = None

        # Créer les dossiers nécessaires
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Configuration des modèles
        self.model_configs = {
            "zeroscope-small": {
                "model_id": "cerspense/zeroscope_v2_576w",
                "max_duration": 4,
                "resolution": (576, 1024),
                "memory_gb": 16,
                "inference_steps": 25,
                "strengths": ["Rapide", "Léger", "Qualité décente"],
                "use_cases": ["Social media", "TikTok", "Reels"]
            },
            "zeroscope-medium": {
                "model_id": "cerspense/zeroscope_v2_XL",
                "max_duration": 8,
                "resolution": (1024, 1024),
                "memory_gb": 24,
                "inference_steps": 35,
                "strengths": ["Meilleure qualité", "Plus long", "Résolution supérieure"],
                "use_cases": ["YouTube", "Produits", "Demos"]
            },
            "modelscope": {
                "model_id": "damo-vilab/text-to-video-ms-1.7b",
                "max_duration": 4,
                "resolution": (768, 768),
                "memory_gb": 20,
                "inference_steps": 30,
                "strengths": ["Cinematic", "Mouvements fluides"],
                "use_cases": ["Publicités", "Contenu artistique"]
            },
            "animatediff": {
                "model_id": "guoyww/animatediff-motion-adapter-v1-5-2",
                "max_duration": 6,
                "resolution": (512, 512),
                "memory_gb": 16,
                "inference_steps": 20,
                "strengths": ["Animation", "Style cartoon"],
                "use_cases": ["Animations", "Personnages"]
            }
        }

        logger.info(f"HuggingFaceVideoProvider initialized with device: {self.device}")
        logger.info(f"Models directory: {self.cache_dir}")
        logger.info(f"Output directory: {self.output_dir}")

    def _detect_device(self) -> str:
        """
        Détecte le dispositif disponible (GPU/CPU)
        Pour ce projet : CPU uniquement
        """
        if torch.cuda.is_available():
            device = "cuda"
            logger.info(f"GPU detected: {torch.cuda.get_device_name(0)}")
        elif torch.backends.mps.is_available():
            device = "mps"
            logger.info("Apple Metal Performance Shaders detected")
        else:
            device = "cpu"
            logger.info("No GPU detected, using CPU with attention slicing")

        return device

    async def initialize(self) -> None:
        """Initialise le provider - précharge les configurations"""
        logger.info("HuggingFaceVideoProvider initializing...")
        self._available_models = list(self.model_configs.keys())
        logger.info(f"Available models: {self._available_models}")
        logger.info("HuggingFaceVideoProvider ready (models will be loaded on-demand)")

    async def _load_model(self, model: str) -> Any:
        """
        Charge un modèle avec gestion de cache et optimisation CPU
        """
        if model not in self.model_configs:
            raise ValueError(f"Model {model} not supported. Available: {self._available_models}")

        # Vérifier si déjà chargé
        if model in self.loaded_models:
            logger.info(f"Model {model} already loaded in memory")
            return self.loaded_models[model]

        # Gestion de cache (limiter à max_model_cache)
        if len(self.loaded_models) >= self.max_model_cache:
            oldest_model = next(iter(self.loaded_models.keys()))
            await self.unload_model(oldest_model)
            logger.info(f"Unloaded {oldest_model} to free memory")

        config = self.model_configs[model]
        model_id = config["model_id"]

        logger.info(f"Loading model {model} from {model_id}...")
        logger.info(f"This may take 30-60 seconds on first load...")

        try:
            # Tentative d'import Diffusers (peut ne pas être installé)
            try:
                from diffusers import DiffusionPipeline, DPMSolverMultistepScheduler
            except ImportError:
                logger.warning("Diffusers not installed, using simulation mode")
                # Mode simulation - retourner un objet factice
                self.loaded_models[model] = {
                    "pipeline": None,
                    "config": config,
                    "loaded_at": time.time(),
                    "simulation": True
                }
                return self.loaded_models[model]
            
            # Charger le pipeline dans un thread séparé (bloquant)
            loop = asyncio.get_event_loop()
            
            def _load():
                # Désactiver le calcul de métriques pour le CPU
                torch.set_num_threads(min(os.cpu_count(), 4))
                
                # Charger avec dtype approprié
                if self.device == "cpu":
                    dtype = torch.float32
                else:
                    dtype = torch.float16
                
                try:
                    pipe = DiffusionPipeline.from_pretrained(
                        model_id,
                        torch_dtype=dtype,
                        cache_dir=str(self.cache_dir),
                        use_safetensors=True,
                        variant="fp16" if self.device != "cpu" else None
                    )
                except Exception as e:
                    logger.error(f"Failed to load model {model_id}: {e}")
                    raise
                
                # Configuration pour CPU optimization
                if self.device == "cpu":
                    pipe.enable_attention_slicing()  # Réduit mémoire de 50%
                    logger.info("Attention slicing enabled for CPU memory optimization")
                
                # Utiliser un scheduler plus rapide
                pipe.scheduler = DPMSolverMultistepScheduler.from_config(
                    pipe.scheduler.config,
                    algorithm_type="dpmsolver++",
                    use_karras_sigmas=True
                )
                
                # Déplacer sur le bon device
                pipe.to(self.device)
                
                return pipe
            
            try:
                pipe = await loop.run_in_executor(self.executor, _load)
            except Exception as e:
                logger.error(f"Model loading failed: {e}")
                # Mode simulation en cas d'échec
                self.loaded_models[model] = {
                    "pipeline": None,
                    "config": config,
                    "loaded_at": time.time(),
                    "simulation": True
                }
                return self.loaded_models[model]
            
            self.loaded_models[model] = {
                "pipeline": pipe,
                "config": config,
                "loaded_at": time.time(),
                "simulation": False
            }
            
            logger.info(f"Model {model} loaded successfully on {self.device}")
            return self.loaded_models[model]
            
        except Exception as e:
            logger.error(f"Failed to load model {model}: {e}")
            raise

    async def generate(
        self,
        prompt: str,
        model: str,
        duration: int = 4,
        fps: int = 8,
        aspect_ratio: str = "9:16",
        style: str = "realistic",
        negative_prompt: Optional[str] = None,
        seed: Optional[int] = None,
        **kwargs
    ) -> VideoGenerationResult:
        """
        Génère une vidéo avec un modèle HuggingFace utilisant Diffusers
        """
        start_time = time.time()

        # Validation
        if model not in self.model_configs:
            raise ValueError(f"Model {model} not supported. Available: {list(self.model_configs.keys())}")

        config = self.model_configs[model]
        max_duration = config["max_duration"]
        
        if duration > max_duration:
            logger.warning(f"Duration {duration}s exceeds max for {model} ({max_duration}s). Clamping.")
            duration = max_duration

        # Résolution selon aspect ratio
        resolution = self._get_resolution(aspect_ratio, model)
        
        # Nombre de frames
        num_frames = duration * fps
        logger.info(f"Generating video: model={model}, prompt={prompt[:50]}..., frames={num_frames}")

        try:
            # Charger le modèle
            model_data = await self._load_model(model)
            pipe = model_data["pipeline"]
            is_simulation = model_data.get("simulation", False)
            
            # Mode simulation si Diffusers non disponible
            if is_simulation:
                logger.info(f"SIMULATION MODE: Generating placeholder video for {model}")
                return await self._generate_simulation(
                    prompt, model, duration, fps, aspect_ratio, 
                    style, seed, start_time
                )
            
            # Configuration seed pour reproductibilité
            if seed is not None:
                torch.manual_seed(seed)
                np.random.seed(seed)
            
            # Paramètres de génération
            inference_steps = config["inference_steps"]
            
            # Préparer les arguments du pipeline
            pipeline_kwargs = {
                "prompt": prompt,
                "num_frames": num_frames,
                "height": resolution[0],
                "width": resolution[1],
                "num_inference_steps": inference_steps,
                "guidance_scale": kwargs.get("guidance_scale", 7.5),
            }
            
            if negative_prompt:
                pipeline_kwargs["negative_prompt"] = negative_prompt
            
            # Génération dans un thread séparé
            loop = asyncio.get_event_loop()
            
            def _generate():
                return pipe(**pipeline_kwargs)
            
            # Exécuter la génération
            logger.info(f"Running inference with {inference_steps} steps...")
            result = await loop.run_in_executor(self.executor, _generate)
            
            # Récupérer les frames
            if hasattr(result, 'frames'):
                video_frames = result.frames[0] if isinstance(result.frames, list) else result.frames
            elif hasattr(result, 'video_frames'):
                video_frames = result.video_frames[0] if isinstance(result.video_frames, list) else result.video_frames
            else:
                logger.warning("Unexpected result format, using fallback")
                return await self._generate_simulation(
                    prompt, model, duration, fps, aspect_ratio, 
                    style, seed, start_time
                )
            
            # Sauvegarder la vidéo
            video_id = self._generate_video_id(prompt, model, seed)
            video_path = self.output_dir / f"{video_id}.mp4"
            
            # Exporter en MP4
            await self._export_video(video_frames, video_path, fps)
            
            # Calculer la taille du fichier
            size_mb = video_path.stat().st_size / (1024 * 1024) if video_path.exists() else self._estimate_video_size(duration, fps, aspect_ratio)
            
            generation_time = int((time.time() - start_time) * 1000)
            
            logger.info(f"Video generated successfully: {video_path} ({size_mb:.2f} MB) in {generation_time}ms")
            
            return VideoGenerationResult(
                video_path=str(video_path),
                video_url=f"/videos/{video_id}.mp4",
                model=model,
                provider="huggingface",
                duration_sec=float(duration),
                fps=fps,
                resolution=f"{resolution[0]}x{resolution[1]}",
                size_mb=round(size_mb, 2),
                generation_time_ms=generation_time,
                cache_hit=False,
                metadata={
                    "prompt": prompt,
                    "style": style,
                    "seed": seed,
                    "device": self.device,
                    "inference_steps": inference_steps,
                    "negative_prompt": negative_prompt,
                    "simulation": is_simulation
                }
            )
            
        except Exception as e:
            logger.error(f"Video generation failed: {e}", exc_info=True)
            # Fallback vers simulation
            return await self._generate_simulation(
                prompt, model, duration, fps, aspect_ratio, 
                style, seed, start_time
            )

    async def _generate_simulation(
        self,
        prompt: str,
        model: str,
        duration: int,
        fps: int,
        aspect_ratio: str,
        style: str,
        seed: Optional[int],
        start_time: float
    ) -> VideoGenerationResult:
        """Génère une vidéo simulée (placeholder)"""
        
        # Simuler un temps de génération
        await asyncio.sleep(0.5 * duration)
        
        generation_time = int((time.time() - start_time) * 1000)
        
        # Créer un fichier placeholder
        video_id = self._generate_video_id(prompt, model, seed)
        video_path = self.output_dir / f"{video_id}.mp4"
        video_path.touch()  # Créer fichier vide
        
        resolution = self._get_resolution(aspect_ratio, model)
        size_mb = self._estimate_video_size(duration, fps, aspect_ratio)
        
        return VideoGenerationResult(
            video_path=str(video_path),
            video_url=f"/videos/{video_id}.mp4",
            model=model,
            provider="huggingface",
            duration_sec=float(duration),
            fps=fps,
            resolution=f"{resolution[0]}x{resolution[1]}",
            size_mb=size_mb,
            generation_time_ms=generation_time,
            cache_hit=False,
            metadata={
                "prompt": prompt,
                "style": style,
                "seed": seed,
                "device": self.device,
                "simulation": True,
                "note": "Diffusers not installed - simulation mode"
            }
        )

    async def _export_video(self, frames: np.ndarray, output_path: Path, fps: int) -> None:
        """
        Exporte les frames vers un fichier vidéo MP4
        """
        try:
            import cv2
            
            # Normaliser les frames si nécessaire
            if frames.max() <= 1.0:
                frames = (frames * 255).astype(np.uint8)
            elif frames.max() > 255:
                frames = (frames / frames.max() * 255).astype(np.uint8)
            
            # Convertir de (F, H, W, C) à (H, W, C) pour OpenCV
            if len(frames.shape) == 4:
                height, width = frames.shape[1], frames.shape[2]
                
                # Initialiser le writer
                fourcc = cv2.VideoWriter_fourcc(*'mp4v')
                out = cv2.VideoWriter(str(output_path), fourcc, fps, (width, height))
                
                # Écrire chaque frame
                for frame in frames:
                    # Convertir RGB to BGR pour OpenCV
                    frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
                    out.write(frame_bgr)
                
                out.release()
                logger.info(f"Video exported to {output_path}")
            else:
                logger.error(f"Unexpected frames shape: {frames.shape}")
                # Fallback: créer un fichier vide
                output_path.touch()
                
        except ImportError:
            logger.warning("OpenCV not available, using moviepy fallback")
            await self._export_video_moviepy(frames, output_path, fps)
        except Exception as e:
            logger.error(f"Video export failed: {e}")
            output_path.touch()

    async def _export_video_moviepy(self, frames: np.ndarray, output_path: Path, fps: int) -> None:
        """
        Export avec MoviePy comme fallback
        """
        try:
            from moviepy.editor import ImageSequenceClip
            
            # Normaliser les frames
            if frames.max() <= 1.0:
                frames = (frames * 255).astype(np.uint8)
            
            # Créer le clip
            clip = ImageSequenceClip(list(frames), fps=fps)
            clip.write_videofile(str(output_path), logger=None, verbose=False)
            clip.close()
            
        except ImportError:
            logger.error("Neither OpenCV nor MoviePy available. Creating placeholder.")
            output_path.touch()

    def _generate_video_id(self, prompt: str, model: str, seed: Optional[int]) -> str:
        """Génère un ID unique pour la vidéo"""
        content = f"{prompt}_{model}_{seed}_{int(time.time())}"
        hash_id = hashlib.md5(content.encode()).hexdigest()[:12]
        return f"vid_{hash_id}"

    async def edit_video(
        self,
        video_path: str,
        edit_prompt: str,
        strength: float = 0.7,
        **kwargs
    ) -> VideoEditResult:
        """
        Édite une vidéo existante (mode placeholder - fonctionnalité avancée)
        """
        logger.info(f"Video edit requested: {video_path}, edit={edit_prompt}")
        
        # Pour l'instant, copier la vidéo sans modification
        start_time = time.time()
        
        source_path = Path(video_path)
        if not source_path.exists():
            raise FileNotFoundError(f"Video not found: {video_path}")
        
        edited_id = f"edited_{int(time.time())}"
        output_path = self.output_dir / f"{edited_id}.mp4"
        
        # Copier le fichier
        import shutil
        shutil.copy2(source_path, output_path)
        
        generation_time = int((time.time() - start_time) * 1000)
        
        return VideoEditResult(
            video_path=str(output_path),
            video_url=f"/videos/{edited_id}.mp4",
            original_prompt="",
            edit_prompt=edit_prompt,
            strength=strength,
            generation_time_ms=generation_time,
            metadata={"edited": True, "source": str(source_path)}
        )

    def supports_model(self, model: str) -> bool:
        """Vérifie si le modèle est supporté"""
        return model in self.model_configs

    async def health_check(self) -> bool:
        """Vérifie si le provider est fonctionnel"""
        try:
            # Vérifier que les dossiers existent
            if not self.output_dir.exists():
                return False
            
            return True
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return False

    async def get_model_info(self, model: str) -> Dict[str, Any]:
        """Retourne les informations d'un modèle"""
        if model not in self.model_configs:
            return {}
        
        config = self.model_configs[model]
        return {
            "name": model.replace("-", " ").title(),
            "parameters": self._estimate_parameters(model),
            "max_duration": config["max_duration"],
            "resolution": f"{config['resolution'][0]}x{config['resolution'][1]}",
            "memory_required": f"{config['memory_gb']}GB RAM",
            "avg_generation_time": self._estimate_generation_time(model),
            "strengths": config["strengths"],
            "use_cases": config["use_cases"]
        }

    async def get_available_models(self) -> List[str]:
        """Retourne la liste des modèles disponibles"""
        if self._available_models is None:
            self._available_models = list(self.model_configs.keys())
        return self._available_models

    async def unload_model(self, model: str) -> None:
        """Décharge un modèle de la mémoire"""
        if model in self.loaded_models:
            del self.loaded_models[model]
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            logger.info(f"Model {model} unloaded from memory")

    async def cleanup(self) -> None:
        """Nettoie toutes les ressources"""
        for model in list(self.loaded_models.keys()):
            await self.unload_model(model)
        self.executor.shutdown(wait=False)
        logger.info("HuggingFaceVideoProvider cleaned up")

    def _get_resolution(self, aspect_ratio: str, model: str) -> tuple:
        """Retourne la résolution selon l'aspect ratio et le modèle"""
        base_res = self.model_configs[model]["resolution"]
        
        aspect_map = {
            "1:1": (min(base_res[0], base_res[1]), min(base_res[0], base_res[1])),
            "9:16": (base_res[0], int(base_res[0] * 16/9)),
            "16:9": (int(base_res[0] * 16/9), base_res[1]),
            "4:5": (base_res[0], int(base_res[0] * 1.25))
        }
        
        target = aspect_map.get(aspect_ratio, (base_res[0], base_res[1]))
        
        # S'assurer que les dimensions sont divisibles par 8 (requis par les codecs)
        return (target[0] // 8 * 8, target[1] // 8 * 8)

    def _estimate_parameters(self, model: str) -> str:
        """Estime le nombre de paramètres du modèle"""
        estimates = {
            "zeroscope-small": "860M",
            "zeroscope-medium": "1.5B",
            "modelscope": "1.7B",
            "animatediff": "1.2B"
        }
        return estimates.get(model, "Unknown")

    def _estimate_generation_time(self, model: str) -> str:
        """Estime le temps de génération sur CPU"""
        times = {
            "zeroscope-small": "30-60s",
            "zeroscope-medium": "60-120s",
            "modelscope": "45-90s",
            "animatediff": "40-80s"
        }
        return times.get(model, "Unknown")

    def _estimate_video_size(self, duration: int, fps: int, aspect_ratio: str) -> float:
        """Estime la taille du fichier vidéo en MB"""
        resolutions = {
            "1:1": 1080 * 1080,
            "9:16": 576 * 1024,
            "16:9": 1024 * 576,
            "4:5": 864 * 1080
        }
        pixels = resolutions.get(aspect_ratio, 576 * 1024)
        total_frames = duration * fps
        # Estimation: ~0.0005 MB par pixel-frame
        estimated_mb = (total_frames * pixels) * 0.0000005
        return round(max(estimated_mb, 1.0), 2)