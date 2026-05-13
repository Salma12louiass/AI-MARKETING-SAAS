"""
Enumerations pour le service Video Generation
"""

from enum import Enum


class GenerationStatus(str, Enum):
    """Statuts de génération vidéo"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CACHED = "cached"


class VideoFormat(str, Enum):
    """Formats de vidéo supportés"""
    MP4 = "mp4"
    WEBM = "webm"
    MOV = "mov"


class VideoQuality(str, Enum):
    """Qualités de vidéo prédéfinies"""
    LOW = "480p"  # 480x854
    MEDIUM = "720p"  # 720x1280
    HIGH = "1080p"  # 1080x1920
    ULTRA = "4K"  # 2160x3840
