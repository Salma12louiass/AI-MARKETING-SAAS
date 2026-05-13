# 🚀 GUIDE - COMMENT AJOUTER UN NOUVEAU MODÈLE OU API

## 🎯 But de ce Guide

Ce guide vous montre comment **ajouter facilement** un nouveau modèle vidéo ou une nouvelle API hébergée à votre service, grâce à l'architecture flexible basée sur le **Strategy Pattern**.

---

## 📋 Table des Matières

1. [Architecture Flexible](#architecture-flexible)
2. [Ajouter un Modèle Open Source](#ajouter-un-modèle-open-source)
3. [Ajouter une API Hébergée](#ajouter-une-api-hébergée)
4. [Exemples Concrets](#exemples-concrets)
5. [Bonnes Pratiques](#bonnes-pratiques)

---

## 🏗️ Architecture Flexible

### Le Strategy Pattern en Action

Votre service utilise une interface commune `BaseVideoProvider` que tous les providers doivent implémenter.

```python
# Tous les providers ont la MÊME interface !

from app.providers import HuggingFaceVideoProvider, RunwayMLVideoProvider

# Provider 1 : Open Source (Gratuit)
provider1 = HuggingFaceVideoProvider()
result1 = await provider1.generate(
    prompt="Product showcase",
    model="zeroscope-small",
    duration=4
)

# Provider 2 : API Hébergée (Payante)
provider2 = RunwayMLVideoProvider(api_key="votre_key")
result2 = await provider2.generate(
    prompt="Product showcase",
    model="gen2",
    duration=4
)

# LES DEUX RÉSULTATS SONT IDENTIQUES EN FORMAT !
print(type(result1))  # <class 'VideoGenerationResult'>
print(type(result2))  # <class 'VideoGenerationResult'>

# MÊMES ATTRIBUTS !
print(result1.video_path)  # "/output/videos/vid_123.mp4"
print(result2.video_path)  # "/output/videos/vid_456.mp4"

print(result1.provider)    # "huggingface"
print(result2.provider)    # "runwayml"
```

---

## ➕ Ajouter un Modèle Open Source

### Étape 1 : Modifier `huggingface_provider.py`

Ouvrez `app/providers/huggingface_provider.py` et ajoutez votre modèle :

```python
# Dans huggingface_provider.py

def _get_model_id(self, model: str) -> str:
    """Map le nom du modèle vers l'ID HuggingFace"""

    model_mappings = {
        # Modèles existants
        "zeroscope-small": "cerspense/zeroscope_v2_576w",
        "zeroscope-medium": "cerspense/zeroscope_v2_XL",
        "modelscope": "damo-vilab/text-to-video-ms-1.7b",

        # VOTRE NOUVEAU MODÈLE (ajoutez ici !)
        "mon-nouveau-modele": "huggingface-id-du-modele",
        "svd": "stabilityai/stable-video-diffusion-img2vid-xt",
        "zeroscope-v2": "cerspense/zeroscope_v2XL",
    }

    return model_mappings.get(model, model)
```

### Étape 2 : Ajouter les spécifications du modèle

Dans la même méthode `get_model_info`, ajoutez les specs :

```python
async def get_model_info(self, model: str) -> Dict[str, Any]:
    """Retourne les informations d'un modèle"""

    model_specs = {
        # Modèles existants
        "zeroscope-small": {
            "name": "Zeroscope Small",
            "parameters": "Moyen",
            "max_duration": 4,
            "resolution": "576x1024",
            "memory_required": "16GB RAM",
            "avg_generation_time": "30-60s",
            "strengths": ["Rapide", "Léger", "Qualité décente"],
            "use_cases": ["Social media", "TikTok", "Reels"]
        },

        # VOTRE NOUVEAU MODÈLE (ajoutez ici !)
        "mon-nouveau-modele": {
            "name": "Mon Nouveau Modèle",
            "parameters": "3.5B",
            "max_duration": 6,
            "resolution": "1024x1024",
            "memory_required": "20GB RAM",
            "avg_generation_time": "45-90s",
            "strengths": ["Qualité supérieure", "Résolution HD", "Cinematic"],
            "use_cases": ["YouTube", "Publicités", "Demos produits"]
        },

        "svd": {
            "name": "Stable Video Diffusion",
            "parameters": "Proprietary",
            "max_duration": 4,
            "resolution": "1024x576",
            "memory_required": "24GB RAM",
            "avg_generation_time": "60-120s",
            "strengths": ["Img2Vid", "Haute qualité", "Stability AI"],
            "use_cases": ["Animation d'images", "Demos produits"]
        },
    }

    return model_specs.get(model, {})
```

### Étape 3 : Mettre à jour `supports_model`

```python
def supports_model(self, model: str) -> bool:
    """Vérifie si le modèle est supporté"""
    supported_models = [
        "zeroscope-small",
        "zeroscope-medium",
        "modelscope",
        "animatediff",

        # VOTRE NOUVEAU MODÈLE (ajoutez ici !)
        "mon-nouveau-modele",
        "svd",
        "zeroscope-v2",
    ]
    return model in supported_models
```

### Étape 4 : Mettre à jour `config/models.yaml`

```yaml
# config/models.yaml

models:
  # Modèles existants
  zeroscope-small:
    provider: huggingface
    model_id: cerspense/zeroscope_v2_576w
    # ...

  # VOTRE NOUVEAU MODÈLE (ajoutez ici !)
  mon-nouveau-modele:
    provider: huggingface
    model_id: huggingface-id-du-modele
    parameters:
      max_duration: 6
      fps: 12
      resolution: "1024x1024"
    requirements:
      memory: "20GB RAM"
      cpu_cores: 10
    use_cases:
      - youtube
      - advertisements
    strengths:
      - "Haute qualité"
      - "Résolution HD"
```

### Étape 5 : C'est tout ! 🎉

Votre nouveau modèle est maintenant intégré ! Utilisez-le :

```python
# Utiliser votre nouveau modèle
result = await video_service.generate(
    prompt="Amazing product showcase",
    model="mon-nouveau-modele",  # Votre nouveau modèle !
    duration=6,
    fps=12
)

# Tout fonctionne automatiquement !
print(result.provider)  # "huggingface"
print(result.model)     # "mon-nouveau-modele"
```

---

## ➕ Ajouter une API Hébergée

### Étape 1 : Créer un nouveau fichier provider

```bash
# Créer le fichier
touch app/providers/monapi_provider.py
```

### Étape 2 : Implémenter la classe

```python
# app/providers/monapi_provider.py

import httpx
import logging
from typing import Dict, Any, Optional
import time

from .base import (
    BaseVideoProvider,
    VideoGenerationResult,
    VideoEditResult,
    ModelInfo
)

logger = logging.getLogger(__name__)


class MonAPIVideoProvider(BaseVideoProvider):
    """
    Provider pour l'API MonAPI

    Exemple d'ajout d'une API hébergée personnalisée
    """

    def __init__(self, api_key: str, timeout: int = 300):
        """
        Initialise le provider MonAPI

        Args:
            api_key: Clé API MonAPI
            timeout: Timeout pour les requêtes
        """
        super().__init__()
        self.api_key = api_key
        self.timeout = timeout
        self.base_url = "https://api.monapi.com/v1"
        self.client = None

        # Mapping des modèles MonAPI
        self.model_mapping = {
            "monapi-model-1": "model-1",
            "monapi-model-2": "model-2",
        }

        logger.info("MonAPIVideoProvider created")

    async def initialize(self) -> None:
        """Initialise le client HTTP"""
        try:
            self.client = httpx.AsyncClient(
                base_url=self.base_url,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                timeout=self.timeout
            )

            # Valider la clé API
            response = await self.client.get("/account")
            if response.status_code == 200:
                logger.info("MonAPI key validated")
            else:
                raise Exception("Invalid MonAPI key")

            self._initialized = True
            logger.info("MonAPIVideoProvider initialized")

        except Exception as e:
            logger.error(f"Failed to initialize MonAPI: {e}")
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
        """Génère une vidéo avec MonAPI"""

        start_time = time.time()

        try:
            # Préparer la requête
            payload = {
                "model": self.model_mapping.get(model, model),
                "prompt": prompt,
                "duration": duration,
                "fps": fps,
                "aspect_ratio": self._map_aspect_ratio(aspect_ratio),
            }

            if negative_prompt:
                payload["negative_prompt"] = negative_prompt

            if seed:
                payload["seed"] = seed

            logger.info(f"Calling MonAPI: model={model}")

            # Appeler l'API MonAPI
            response = await self.client.post("/generate", json=payload)
            response.raise_for_status()

            # Parser la réponse
            api_result = response.json()

            generation_time = int((time.time() - start_time) * 1000)

            # Créer le résultat standardisé
            result = VideoGenerationResult(
                video_path=api_result.get("video_path", ""),
                video_url=api_result.get("video_url", ""),
                model=model,
                provider="monapi",
                duration_sec=float(duration),
                fps=fps,
                resolution=self._get_resolution(aspect_ratio),
                size_mb=api_result.get("size_mb", 10.0),
                generation_time_ms=generation_time,
                cache_hit=False,
                metadata={
                    "api_provider": "MonAPI",
                    "request_id": api_result.get("request_id"),
                }
            )

            logger.info(f"MonAPI generation completed")
            return result

        except Exception as e:
            logger.error(f"MonAPI generation failed: {e}")
            raise

    async def edit_video(
        self,
        video_path: str,
        edit_prompt: str,
        strength: float = 0.7,
        **kwargs
    ) -> VideoEditResult:
        """Édite une vidéo (si supporté par MonAPI)"""
        # Implémentez selon la documentation MonAPI
        pass

    def supports_model(self, model: str) -> bool:
        """Vérifie si MonAPI supporte ce modèle"""
        return model in self.model_mapping

    async def health_check(self) -> bool:
        """Vérifie si MonAPI est accessible"""
        try:
            if not self.client:
                return False
            response = await self.client.get("/health")
            return response.status_code == 200
        except:
            return False

    async def get_model_info(self, model: str) -> ModelInfo:
        """Retourne les infos sur un modèle MonAPI"""

        model_specs = {
            "monapi-model-1": ModelInfo(
                model_id="monapi-model-1",
                name="MonAPI Model 1",
                parameters="Proprietary",
                max_duration=5,
                resolution="1024x1024",
                memory_required="N/A (Cloud)",
                avg_generation_time="30-60s",
                strengths=["Rapide", "Haute qualité"],
                use_cases=["Social media", "Publicités"]
            ),
            "monapi-model-2": ModelInfo(
                model_id="monapi-model-2",
                name="MonAPI Model 2",
                parameters="Proprietary",
                max_duration=10,
                resolution="1920x1080",
                memory_required="N/A (Cloud)",
                avg_generation_time="60-120s",
                strengths=["Plus long", "Meilleure qualité"],
                use_cases=["YouTube", "Films"]
            )
        }

        if model not in model_specs:
            raise ValueError(f"Model {model} not supported by MonAPI")

        return model_specs[model]

    # Méthodes utilitaires
    def _map_aspect_ratio(self, ratio: str) -> str:
        mapping = {
            "1:1": "square",
            "9:16": "portrait",
            "16:9": "landscape",
        }
        return mapping.get(ratio, "portrait")

    def _get_resolution(self, aspect_ratio: str) -> str:
        resolutions = {
            "1:1": "1024x1024",
            "9:16": "1024x1820",
            "16:9": "1920x1080",
        }
        return resolutions.get(aspect_ratio, "1024x1820")

    async def cleanup(self) -> None:
        """Nettoie les ressources"""
        if self.client:
            await self.client.aclose()
        await super().cleanup()
```

### Étape 3 : Ajouter l'import

```python
# app/providers/__init__.py

from .monapi_provider import MonAPIVideoProvider

__all__.extend([
    "MonAPIVideoProvider",
])
```

### Étape 4 : Mettre à jour la configuration

```yaml
# config/models.yaml

models:
  monapi-model-1:
    provider: monapi  # Nouveau provider !
    model_id: model-1
    parameters:
      max_duration: 5
      fps: 16
    requirements:
      api_key: true
      account_required: true
    cost_per_generation: 0.05  # $0.05 par génération
    use_cases:
      - social_media
```

### Étape 5 : Utiliser votre nouvelle API !

```python
# Utiliser votre nouvelle API
from app.providers import MonAPIVideoProvider

provider = MonAPIVideoProvider(api_key="votre_api_key")
await provider.initialize()

result = await provider.generate(
    prompt="Amazing product demo",
    model="monapi-model-1",
    duration=5
)

# Le résultat est TOUJOURS une VideoGenerationResult !
print(result.provider)  # "monapi"
print(result.model)     # "monapi-model-1"
print(result.video_url) # URL de la vidéo
```

---

## 📚 Exemples Concrets

### Exemple 1 : Ajouter Stable Video Diffusion (SVD)

```python
# Dans huggingface_provider.py

# 1. Ajouter au mapping
model_mappings = {
    "zeroscope-small": "cerspense/zeroscope_v2_576w",
    "svd": "stabilityai/stable-video-diffusion-img2vid-xt",  # NOUVEAU
}

# 2. Ajouter aux specs
model_specs = {
    "svd": {
        "name": "Stable Video Diffusion",
        "parameters": "Proprietary",
        "max_duration": 4,
        "resolution": "1024x576",
        "memory_required": "24GB RAM",
        "avg_generation_time": "60-120s",
        "strengths": ["Img2Vid", "Haute qualité"],
        "use_cases": ["Animation d'images", "Demos produits"]
    },
}

# 3. Ajouter à supports_model
supported_models = [
    "zeroscope-small",
    "svd",  # NOUVEAU
]
```

### Exemple 2 : Ajouter API RunwayML (Déjà fait !)

```python
# Le provider existe déjà : app/providers/runwayml_provider.py

# Pour l'utiliser :
from app.providers import RunwayMLVideoProvider

# 1. Décommenter l'import dans __init__.py
from .runwayml_provider import RunwayMLVideoProvider

# 2. Utiliser
provider = RunwayMLVideoProvider(api_key="votre_key")
await provider.initialize()

result = await provider.generate(
    prompt="Luxury car commercial",
    model="gen2",
    duration=5
)

# Ça marche tout de suite !
print(result.provider)  # "runwayml"
```

---

## ✅ Bonnes Pratiques

### 1. TOUJOURS retourner une VideoGenerationResult

Peu importe le provider (open source ou API), le résultat doit TOUJOURS être le même format :

```python
# ✅ BON - Toujours le même format
result = VideoGenerationResult(
    video_path="...",
    video_url="...",
    model="...",
    provider="monapi",  # Différent ici
    duration_sec=4.0,
    fps=8,
    resolution="1024x1024",
    size_mb=12.5,
    generation_time_ms=45000,
    cache_hit=False,
    metadata={...}
)

# ❌ MAUVAIS - Format différent
result = {
    "video": "...",
    "url": "...",
    # Format différent = casse l'architecture !
}
```

### 2. Gérer les erreurs proprement

```python
async def generate(self, ...):
    try:
        # Votre logique
        pass
    except httpx.HTTPStatusError as e:
        logger.error(f"API error: {e}")
        raise ModelNotSupportedError(f"Model {model} not supported")
    except Exception as e:
        logger.error(f"Generation failed: {e}")
        raise GenerationException(f"Failed to generate: {e}")
```

### 3. Documenter vos modèles

```yaml
# config/models.yaml

mon-nouveau-modele:
  name: "Mon Nouveau Modèle"
  description: "Modèle pour vidéos cinématiques"
  parameters: "3.5B"
  strengths:
    - "Qualité supérieure"
    - "Rapide"
  use_cases:
    - "YouTube"
    - "Publicités"
  avg_generation_time: "30-60s"
  cost_per_generation: 0  # Gratuit
  # Documentez tout !
```

### 4. Tester avant de déployer

```python
# tests/test_monapi_provider.py

import pytest
from app.providers.monapi_provider import MonAPIVideoProvider

@pytest.mark.asyncio
async def test_monapi_generate():
    """Test la génération avec MonAPI"""
    provider = MonAPIVideoProvider(api_key="test_key")
    await provider.initialize()

    result = await provider.generate(
        prompt="Test video",
        model="monapi-model-1",
        duration=4
    )

    assert isinstance(result, VideoGenerationResult)
    assert result.provider == "monapi"
    assert result.model == "monapi-model-1"
```

---

## 🎉 Conclusion

Votre service vidéo est **maintenant flexible et extensible** !

### Ce que vous pouvez faire facilement :

✅ Ajouter un modèle open source en 5 minutes
✅ Ajouter une API hébergée en 30 minutes
✅ Permuter entre providers sans changer le code
✅ Avoir une architecture cohérente avec text-gen et image-gen
✅ Faciliter la maintenance et les tests

### Architecture Cohérente

```
text-gen/  : BaseLLMProvider → HuggingFaceProvider, OpenAIProvider, ...
image-gen/ : BaseImageProvider → HuggingFaceProvider, StabilityAIProvider, ...
video-gen/ : BaseVideoProvider → HuggingFaceProvider, RunwayMLProvider, ...
```

**MOTIF :** TOUJOURS la même architecture Strategy Pattern !

---

**Date :** 28 Avril 2026
**Version :** 1.0.0
**Service :** Video Generation Service

**Bon développement ! 🚀**
