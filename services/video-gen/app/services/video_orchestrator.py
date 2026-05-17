# app/services/video_orchestrator.py (COMPLET - VERSION TIKTOK/REELS STYLE)

import httpx
import asyncio
from pathlib import Path
import logging
import time
import base64
import re
import math
from typing import Dict, Any, Optional
from datetime import datetime

from moviepy.editor import (
    ImageClip,
    AudioFileClip,
    VideoFileClip,
    CompositeVideoClip,
    TextClip,
    ImageSequenceClip,
    concatenate_videoclips
)

from moviepy.video.fx.fadein import fadein
from moviepy.video.fx.fadeout import fadeout

logger = logging.getLogger(__name__)


class VideoOrchestrator:
    """
    Orchestre la création de vidéos marketing style TikTok/Reels:
    1. Génère une image via image-gen
    2. Génère un script marketing intelligent
    3. Génère une voix via voice-gen à partir du script
    4. Anime l'image (Zoom pulsé, rotation, shake)
    5. Fusionne audio + vidéo
    """

    def __init__(
        self,
        image_api_url: str,
        voice_api_url: str,
        text_api_url: str = "http://localhost:8000",
        output_dir: str = "./output/videos",
        timeout: int = 300,
        enable_subtitles: bool = False
    ):
        self.image_api_url = image_api_url.rstrip('/')
        self.voice_api_url = voice_api_url.rstrip('/')
        self.text_api_url = text_api_url.rstrip('/')
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.timeout = timeout
        self.enable_subtitles = enable_subtitles

        # Configuration animation TikTok-style
        self.fade_duration = 0.2
        self.fps = 30  # 30 fps pour plus de fluidité
        self.max_zoom = 1.15  # Zoom max 15%
        self.rotation_amplitude = 1.5  # Rotation max ±1.5 degrés
        self.shake_amplitude = 3  # Shake max 3 pixels

        # Scripts marketing par catégorie (fallback)
        self.marketing_scripts = {
            "football": [
                "Regardez cette magnifique complicité sur le terrain !",
                "Le football, un sport qui rassemble les générations.",
                "Partagez des moments uniques en famille autour du ballon rond.",
                "La passion du football se transmet de père en fils.",
                "Vivez l'émotion du sport avec nos équipements de qualité.",
                "Créez des souvenirs inoubliables sur le terrain."
            ],
            "rose": [
                "Découvrez la beauté intemporelle de notre nouvelle collection.",
                "Une rose rouge pour exprimer vos plus beaux sentiments.",
                "L'élégance à l'état pur, pour les moments qui comptent.",
                "Offrez le luxe de la nature avec nos produits d'exception.",
                "La rose, symbole d'amour et de passion éternelle.",
                "Émerveillez-vous devant la perfection de la nature."
            ],
            "watch": [
                "L'élégance au poignet, pour les amateurs de belles choses.",
                "Notre nouvelle collection de montres allie tradition et modernité.",
                "Chaque seconde compte, portez ce qui vous ressemble.",
                "Le temps est précieux, offrez-vous le meilleur.",
                "Une montre suisse pour les moments importants de la vie.",
                "Alliez style et précision avec nos créations uniques."
            ],
            "perfume": [
                "Laissez-vous envoûter par notre nouveau parfum signature.",
                "Une fragrance unique pour révéler votre personnalité.",
                "L'art de la parfumerie française à portée de main.",
                "Sublimez vos sens avec nos créations olfactives.",
                "Le parfum ultime pour les connaisseurs exigeants.",
                "Une senteur qui laisse une empreinte inoubliable."
            ],
            "car": [
                "Découvrez l'excellence automobile dans sa plus pure expression.",
                "Puissance, élégance et innovation réunies en un seul véhicule.",
                "Vivez l'expérience de conduite ultime.",
                "Notre nouvelle gamme allie performance et respect de l'environnement.",
                "Le luxe automobile redéfini pour les passionnés.",
                "Conduisez l'avenir dès aujourd'hui."
            ],
            "food": [
                "Savourez des moments de pur plaisir gastronomique.",
                "Nos chefs ont créé des recettes exceptionnelles pour vous.",
                "L'art culinaire à la française dans votre assiette.",
                "Des saveurs authentiques pour éveiller vos papilles.",
                "La gastronomie rendue accessible à tous.",
                "Vivez une expérience culinaire inoubliable."
            ],
            "default": [
                "Découvrez notre nouvelle collection exceptionnelle.",
                "Des produits uniques pour des moments uniques.",
                "L'excellence à portée de main, vivez l'expérience.",
                "Qualité et élégance, notre engagement depuis toujours.",
                "Offrez-vous le meilleur avec notre gamme premium.",
                "Créez des souvenirs inoubliables avec nos produits."
            ]
        }

        logger.info("🎬 VideoOrchestrator initialized - TIKTOK/REELS STYLE")
        logger.info(f"   Image API: {self.image_api_url}")
        logger.info(f"   Voice API: {self.voice_api_url}")
        logger.info(f"   Output dir: {self.output_dir}")
        logger.info(f"   FPS: {self.fps}, Max Zoom: {self.max_zoom*100:.0f}%")

    async def initialize(self) -> None:
        """Vérifie que les services externes sont accessibles"""
        logger.info("🔍 Checking external services...")
        
        image_ok = await self._check_service(self.image_api_url)
        if not image_ok:
            logger.warning(f"⚠️ Image-gen service not reachable at {self.image_api_url}")
        
        voice_ok = await self._check_service(self.voice_api_url)
        if not voice_ok:
            logger.warning(f"⚠️ Voice-gen service not reachable at {self.voice_api_url}")
        
        if image_ok and voice_ok:
            logger.info("✅ All external services are reachable")

    async def _check_service(self, base_url: str) -> bool:
        """Vérifie si un service est accessible"""
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{base_url}/health")
                return response.status_code == 200
        except Exception as e:
            logger.debug(f"Service check failed for {base_url}: {e}")
            return False

    async def generate_marketing_video(
        self,
        prompt: str,
        duration: int = 15,
        aspect_ratio: str = "9:16",
        style: str = "realistic",
        language: str = "auto",
        improve_prompt: bool = True,
        add_subtitles: bool = False
    ) -> Dict[str, Any]:
        """
        Workflow complet de génération de vidéo marketing style TikTok/Reels
        """
        start_time = time.time()
        
        logger.info("=" * 60)
        logger.info(f"🎬 Starting TikTok-style marketing video generation")
        logger.info(f"   Prompt: {prompt[:100]}...")
        logger.info(f"   Duration: {duration}s")
        logger.info(f"   Aspect ratio: {aspect_ratio}")
        logger.info("=" * 60)

        try:
            # 1️⃣ Améliorer le prompt pour l'image
            image_prompt = self._enhance_prompt_for_image(prompt, style) if improve_prompt else prompt
            logger.info(f"✨ Image prompt: {image_prompt[:100]}...")

            # 2️⃣ Générer le script marketing intelligent
            script = await self._generate_marketing_script(prompt, duration, language)
            logger.info(f"📝 Marketing script: {script[:150]}...")

            # 3️⃣ Générer l'image
            image_data_base64 = await self._generate_image(image_prompt, aspect_ratio)
            image_path = await self._save_image_from_base64(image_data_base64)
            logger.info(f"🖼️ Image saved: {image_path}")

            # 4️⃣ Générer la voix à partir du SCRIPT
            audio_path = await self._generate_voice_from_script(script, duration, language)
            logger.info(f"🎤 Voice saved: {audio_path}")

            # 5️⃣ Animer l'image en style TikTok/Reels
            video_path = await self._animate_tiktok_style(
                image_path,
                duration,
                aspect_ratio
            )
            logger.info(f"🎞️ TikTok-style animation created: {video_path}")

            # 6️⃣ Fusionner audio + vidéo
            final_path = await self._merge_audio_video(video_path, audio_path)
            logger.info(f"🔊 Audio merged: {final_path}")

            # 7️⃣ Ajouter des sous-titres (optionnel)
            if add_subtitles or self.enable_subtitles:
                final_path = await self._add_subtitles(final_path, script, duration)
                logger.info(f"📝 Subtitles added: {final_path}")

            # Calculer les métriques
            generation_time_ms = int((time.time() - start_time) * 1000)
            size_mb = Path(final_path).stat().st_size / (1024 * 1024)
            
            logger.info("=" * 60)
            logger.info(f"✅ TikTok-style video generated successfully!")
            logger.info(f"   Path: {final_path}")
            logger.info(f"   Size: {size_mb:.2f} MB")
            logger.info(f"   Time: {generation_time_ms}ms")
            logger.info("=" * 60)

            return {
                "video_path": final_path,
                "image_path": image_path,
                "audio_path": audio_path,
                "script": script,
                "size_mb": round(size_mb, 2),
                "generation_time_ms": generation_time_ms,
                "resolution": self._get_resolution(aspect_ratio),
                "duration": duration,
                "language": language,
                "prompt": prompt
            }

        except Exception as e:
            logger.error(f"❌ Video generation failed: {e}", exc_info=True)
            raise

    async def _animate_tiktok_style(
        self,
        image_path: str,
        duration: int,
        aspect_ratio: str
    ) -> str:
        """
        Animation TikTok/Reels style avec:
        - Zoom pulsé (effet heartbeat)
        - Légère rotation continue
        - Micro-shake (caméra main)
        - Transition fluide
        """
        logger.info(f"🎬 Creating TIKTOK-STYLE animation...")
        
        try:
            from PIL import Image as PILImage
            import numpy as np
            
            # Dimensions cibles
            target_size = self._get_size(aspect_ratio)
            target_w, target_h = target_size
            
            # Charger l'image
            pil_img = PILImage.open(image_path).convert('RGB')
            img_w, img_h = pil_img.size
            
            # Redimensionner pour couvrir l'écran
            scale_fill = max(target_w / img_w, target_h / img_h)
            base_size = (int(img_w * scale_fill), int(img_h * scale_fill))
            base_img = pil_img.resize(base_size, PILImage.Resampling.LANCZOS)
            
            # Paramètres temporels
            total_frames = int(duration * self.fps)
            intro_frames = int(total_frames * 0.12)  # 12% intro
            outro_frames = int(total_frames * 0.10)  # 10% outro
            middle_frames = total_frames - intro_frames - outro_frames
            
            frames = []
            
            for i in range(total_frames):
                t = i / self.fps  # temps en secondes
                progress = i / total_frames
                
                # === CALCUL DU ZOOM ===
                if i < intro_frames:
                    # INTRO: Zoom in rapide avec rebond
                    intro_progress = i / intro_frames
                    zoom = 1.0 + intro_progress * 0.12
                    # Rebond à la fin de l'intro
                    if intro_progress > 0.7:
                        bounce = math.sin((intro_progress - 0.7) * 20) * 0.02
                        zoom += bounce
                        
                elif i > total_frames - outro_frames:
                    # OUTRO: Zoom out élégant
                    outro_progress = (i - (total_frames - outro_frames)) / outro_frames
                    zoom = 1.12 - outro_progress * 0.12
                else:
                    # MIDDLE: Zoom pulsé (effet heartbeat)
                    middle_progress = (i - intro_frames) / middle_frames
                    # Pulsation rythmique
                    pulse = 1.0 + math.sin(middle_progress * math.pi * 4) * 0.03
                    # Mouvement lent de va-et-vient
                    slow_zoom = 1.04 + math.sin(middle_progress * math.pi) * 0.04
                    zoom = slow_zoom * pulse
                    zoom = max(1.0, min(1.15, zoom))
                
                # === LÉGÈRE ROTATION ===
                rotation = 0
                if i < intro_frames:
                    # Tilt à l'entrée
                    rotation = math.sin(i * 0.3) * 2
                else:
                    # Rotation subtile continue
                    rotation = math.sin(t * 1.2) * 1.2
                
                # === MICRO-SHAKE (caméra main) ===
                shake_x = 0
                shake_y = 0
                if 0.2 < t < duration - 0.5:
                    # Shake plus prononcé au milieu
                    intensity = 2.5
                    shake_x = int(intensity * math.sin(t * 35) * math.sin(t * 1.5))
                    shake_y = int(intensity * math.cos(t * 28) * math.sin(t * 1.8))
                
                # Appliquer le zoom
                new_w = int(base_size[0] * zoom)
                new_h = int(base_size[1] * zoom)
                resized = base_img.resize((new_w, new_h), PILImage.Resampling.LANCZOS)
                frame = np.array(resized)
                
                # Appliquer la rotation
                if rotation != 0:
                    pil_frame = PILImage.fromarray(frame)
                    rotated = pil_frame.rotate(rotation, expand=True, resample=PILImage.Resampling.BICUBIC)
                    frame = np.array(rotated)
                    new_w, new_h = frame.shape[1], frame.shape[0]
                
                # Recadrer avec effet shake
                start_x = (new_w - target_w) // 2 + shake_x
                start_y = (new_h - target_h) // 2 + shake_y
                start_x = max(0, min(start_x, new_w - target_w))
                start_y = max(0, min(start_y, new_h - target_h))
                
                cropped = frame[start_y:start_y + target_h, start_x:start_x + target_w]
                
                # Compléter si nécessaire
                if cropped.shape[1] < target_w or cropped.shape[0] < target_h:
                    final = np.zeros((target_h, target_w, 3), dtype=np.uint8)
                    final[:cropped.shape[0], :cropped.shape[1]] = cropped
                    cropped = final
                
                frames.append(cropped)
            
            # Créer le clip vidéo
            animated_clip = ImageSequenceClip(frames, fps=self.fps)
            
            # Ajouter fade in/out
            animated_clip = animated_clip.fx(fadein, 0.15).fx(fadeout, 0.15)
            
            # Sauvegarder
            timestamp = int(time.time())
            output_path = self.output_dir / f"tiktok_style_{timestamp}.mp4"
            
            animated_clip.write_videofile(
                str(output_path),
                fps=self.fps,
                codec="libx264",
                audio=False,
                logger=None,
                threads=4
            )
            
            animated_clip.close()
            
            logger.info(f"✅ TikTok-style animation saved: {output_path}")
            return str(output_path)
            
        except Exception as e:
            logger.error(f"Failed to create TikTok animation: {e}")
            return await self._animate_simple_fallback(image_path, duration, aspect_ratio)

    async def _animate_simple_fallback(
        self,
        image_path: str,
        duration: int,
        aspect_ratio: str
    ) -> str:
        """Animation simple de fallback"""
        try:
            from PIL import Image as PILImage
            import numpy as np
            
            target_size = self._get_size(aspect_ratio)
            target_w, target_h = target_size
            
            pil_img = PILImage.open(image_path).convert('RGB')
            img_w, img_h = pil_img.size
            
            scale_fill = max(target_w / img_w, target_h / img_h)
            base_size = (int(img_w * scale_fill), int(img_h * scale_fill))
            base_img = pil_img.resize(base_size, PILImage.Resampling.LANCZOS)
            
            frames = []
            total_frames = int(duration * self.fps)
            
            for i in range(total_frames):
                t = i / self.fps
                zoom = 1.0 + (t / duration) * 0.08
                
                new_w = int(base_size[0] * zoom)
                new_h = int(base_size[1] * zoom)
                resized = base_img.resize((new_w, new_h), PILImage.Resampling.LANCZOS)
                frame = np.array(resized)
                
                start_x = (new_w - target_w) // 2
                start_y = (new_h - target_h) // 2
                start_x = max(0, start_x)
                start_y = max(0, start_y)
                
                cropped = frame[start_y:start_y + target_h, start_x:start_x + target_w]
                
                if cropped.shape[1] < target_w or cropped.shape[0] < target_h:
                    final = np.zeros((target_h, target_w, 3), dtype=np.uint8)
                    final[:cropped.shape[0], :cropped.shape[1]] = cropped
                    cropped = final
                
                frames.append(cropped)
            
            animated_clip = ImageSequenceClip(frames, fps=self.fps)
            
            timestamp = int(time.time())
            output_path = self.output_dir / f"simple_anim_{timestamp}.mp4"
            
            animated_clip.write_videofile(
                str(output_path),
                fps=self.fps,
                codec="libx264",
                audio=False,
                logger=None,
                threads=4
            )
            
            animated_clip.close()
            return str(output_path)
            
        except Exception as e:
            logger.error(f"Fallback failed: {e}")
            timestamp = int(time.time())
            output_path = self.output_dir / f"static_{timestamp}.mp4"
            clip = ImageClip(image_path).set_duration(duration)
            target_size = self._get_size(aspect_ratio)
            clip = clip.resize(height=target_size[1])
            clip.write_videofile(str(output_path), fps=self.fps, audio=False, logger=None)
            clip.close()
            return str(output_path)

    async def _generate_marketing_script(self, prompt: str, duration: int, language: str) -> str:
        """Génère un script marketing intelligent"""
        logger.info("📝 Generating intelligent marketing script...")
        
        target_lang = "fr" if "français" in language.lower() or language.lower() in ["fr", "auto"] else "en"
        subject = self._extract_subject(prompt)
        target_words = int(duration * 2.5)
        
        return self._get_fallback_script(subject, target_words, target_lang)

    def _extract_subject(self, prompt: str) -> str:
        """Extrait le sujet principal du prompt"""
        clean = prompt.lower()
        
        keywords = {
            "football": ["football", "soccer", "ballon", "jouer au foot", "match", "terrain"],
            "rose": ["rose", "fleur", "red rose", "bouquet", "jardin"],
            "watch": ["watch", "montre", "horloge", "timepiece", "rolex"],
            "perfume": ["perfume", "parfum", "fragrance", "senteur", "eau de parfum", "flacon"],
            "car": ["car", "voiture", "automobile", "vehicle", "ferrari", "porsche", "tesla"],
            "food": ["food", "nourriture", "cuisine", "plat", "restaurant", "gastronomie"],
        }
        
        for category, words in keywords.items():
            for word in words:
                if word in clean:
                    return category
        
        return "default"

    def _get_fallback_script(self, subject: str, target_words: int, language: str) -> str:
        """Récupère un script de fallback basé sur les catégories"""
        category = subject if subject in self.marketing_scripts else "default"
        scripts_list = self.marketing_scripts.get(category, self.marketing_scripts["default"])
        
        script = ""
        current_words = 0
        
        while current_words < target_words:
            for sentence in scripts_list:
                script += sentence + " "
                current_words = len(script.split())
                if current_words >= target_words:
                    break
        
        return script.strip()

    async def _generate_voice_from_script(self, script: str, duration: int, language: str) -> str:
        """Génère la voix à partir du script"""
        logger.info(f"🎤 Generating voice from script...")
        
        voice_language = "fr" if "français" in language.lower() or language.lower() in ["fr", "auto"] else "en"
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.voice_api_url}/api/v1/generate",
                    json={"text": script, "language": voice_language, "speaker": "female"}
                )
                response.raise_for_status()
                
                content_type = response.headers.get("content-type", "")
                
                if "audio/" in content_type or "octet-stream" in content_type:
                    timestamp = int(time.time())
                    audio_path = self.output_dir / f"voice_{timestamp}.wav"
                    with open(audio_path, "wb") as f:
                        f.write(response.content)
                    return str(audio_path)
                else:
                    result = response.json()
                    if "audio_path" in result:
                        return result["audio_path"]
                    
        except Exception as e:
            logger.error(f"Voice generation failed: {e}")
            return await self._create_dummy_audio(duration)

    async def _generate_image(self, prompt: str, aspect_ratio: str) -> str:
        """Appelle le service image-gen"""
        logger.info(f"🖼️ Calling image-gen...")
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.image_api_url}/api/v1/generate/image",
                    json={"prompt": prompt, "size": "512x512", "num_inference_steps": 12}
                )
                response.raise_for_status()
                result = response.json()
                
                if "image_base64" in result:
                    return result["image_base64"]
                raise Exception("No image_base64 in response")
                
        except Exception as e:
            logger.error(f"Image generation failed: {e}")
            raise

    async def _save_image_from_base64(self, base64_data: str) -> str:
        """Sauvegarde l'image base64"""
        image_bytes = base64.b64decode(base64_data)
        timestamp = int(time.time())
        image_path = self.output_dir / f"image_{timestamp}.png"
        
        with open(image_path, "wb") as f:
            f.write(image_bytes)
        
        return str(image_path)

    async def _merge_audio_video(self, video_path: str, audio_path: str) -> str:
        """Fusionne la vidéo avec l'audio"""
        logger.info(f"🔊 Merging audio and video...")
        
        video = VideoFileClip(video_path)
        
        try:
            audio = AudioFileClip(audio_path)
        except:
            from moviepy.audio.AudioClip import AudioClip
            import numpy as np
            audio = AudioClip(lambda t: np.zeros(2), duration=video.duration)
        
        if audio.duration > video.duration:
            audio = audio.subclip(0, video.duration)
        elif audio.duration < video.duration:
            video = video.subclip(0, audio.duration)
        
        final = video.set_audio(audio)
        
        timestamp = int(time.time())
        output_path = self.output_dir / f"final_{timestamp}.mp4"
        
        final.write_videofile(
            str(output_path),
            fps=self.fps,
            codec="libx264",
            audio_codec="aac",
            logger=None,
            threads=4
        )
        
        video.close()
        audio.close()
        final.close()
        
        return str(output_path)

    async def _create_dummy_audio(self, duration: int) -> str:
        """Crée un audio factice"""
        try:
            from moviepy.audio.AudioClip import AudioClip
            import numpy as np
            
            output_path = self.output_dir / f"silence_{int(time.time())}.mp3"
            audio_clip = AudioClip(lambda t: np.zeros(2), duration=duration, fps=22050)
            audio_clip.write_audiofile(str(output_path), fps=22050, logger=None)
            audio_clip.close()
            return str(output_path)
        except:
            output_path = self.output_dir / f"silence_{int(time.time())}.txt"
            output_path.touch()
            return str(output_path)

    async def _add_subtitles(self, video_path: str, text: str, duration: int) -> str:
        """Ajoute des sous-titres"""
        try:
            video = VideoFileClip(video_path)
            
            txt_clip = TextClip(
                text,
                fontsize=40,
                color='white',
                font='Arial',
                stroke_color='black',
                stroke_width=2,
                method='caption',
                size=(video.w * 0.9, None)
            ).set_position(('center', 'bottom')).set_duration(duration)
            
            final = CompositeVideoClip([video, txt_clip])
            
            timestamp = int(time.time())
            output_path = self.output_dir / f"with_subtitles_{timestamp}.mp4"
            
            final.write_videofile(
                str(output_path),
                fps=self.fps,
                codec="libx264",
                audio_codec="aac",
                logger=None,
                threads=4
            )
            
            video.close()
            final.close()
            
            return str(output_path)
        except:
            return video_path

    def _enhance_prompt_for_image(self, prompt: str, style: str) -> str:
        """Améliore le prompt pour l'image"""
        style_keywords = {
            "realistic": "high quality, professional, detailed, 4k, sharp",
            "cinematic": "cinematic, dramatic lighting, film grain",
            "animated": "animated, colorful, vibrant"
        }
        keywords = style_keywords.get(style, style_keywords["realistic"])
        return f"{keywords}, {prompt}, product photography, studio lighting"

    def _get_size(self, aspect_ratio: str) -> tuple:
        sizes = {"1:1": (1080, 1080), "9:16": (1080, 1920), "16:9": (1920, 1080)}
        return sizes.get(aspect_ratio, (1080, 1920))

    def _get_resolution(self, aspect_ratio: str) -> str:
        resolutions = {"1:1": "1080x1080", "9:16": "1080x1920", "16:9": "1920x1080"}
        return resolutions.get(aspect_ratio, "1080x1920")