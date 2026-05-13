"""
Video Generation Providers - Architecture Flexible et Extensible

Ce package utilise le Strategy Pattern pour permettre d'ajouter facilement
de nouveaux providers de génération vidéo (open source ou APIs hébergées).

PROVIDERS DISPONIBLES :
- HuggingFaceVideoProvider : Modèles open source (Zeroscope, ModelScope, etc.)
- RunwayMLVideoProvider : API hébergée RunwayML Gen-2/Gen-3
- PikaLabsVideoProvider : API hébergée Pika Labs (exemple)

COMMENT AJOUTER UN NOUVEAU PROVIDER :

1. Créer un nouveau fichier dans ce dossier (ex: monprovider_provider.py)
2. Créer une classe qui hérite de BaseVideoProvider
3. Implémenter les méthodes abstraites
4. Ajouter l'import ici dans __init__.py
5. C'est tout ! Le reste de l'architecture fonctionne automatiquement

EXEMLE D'AJOUT RAPIDE :

    # 1. Créer monprovider_provider.py
    from .base import BaseVideoProvider, VideoGenerationResult

    class MonProviderVideoProvider(BaseVideoProvider):
        async def initialize(self): ...
        async def generate(self, ...): ...
        async def edit_video(self, ...): ...
        def supports_model(self, model): ...
        async def health_check(self): ...
        async def get_model_info(self, model): ...

    # 2. Ajouter l'import ici (dans __init__.py)
    from .monprovider_provider import MonProviderVideoProvider

    # 3. Utiliser !
    from app.providers import MonProviderVideoProvider

    provider = MonProviderVideoProvider()
    result = await provider.generate(prompt="...", model="monmodel")

    # Le résultat est TOUJOURS une VideoGenerationResult !
"""

from .base import (
    BaseVideoProvider,
    VideoGenerationResult,
    VideoEditResult,
    ModelInfo,
    VideoResolution,
    VideoStyle
)
from .huggingface_provider import HuggingFaceVideoProvider

# Providers Open Source (Gratuits)
__all__ = [
    "BaseVideoProvider",
    "VideoGenerationResult",
    "VideoEditResult",
    "ModelInfo",
    "VideoResolution",
    "VideoStyle",
    "HuggingFaceVideoProvider",
]

# Providers API Hébergées (Payantes) - À décommenter quand nécessaire
# Ces providers sont des exemples montrant comment ajouter des APIs hébergées
#
# from .runwayml_provider import RunwayMLVideoProvider
# from .pikalabs_provider import PikaLabsVideoProvider
# from .stability_video_provider import StabilityVideoProvider
#
# __all__.extend([
#     "RunwayMLVideoProvider",
#     "PikaLabsVideoProvider",
#     "StabilityVideoProvider",
# ])
