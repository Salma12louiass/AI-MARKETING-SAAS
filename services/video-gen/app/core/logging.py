"""
Configuration du logging pour le service Video Generation
"""

import logging
import sys
from pathlib import Path
from .config import settings


def setup_logging():
    """Configure le logging pour l'application"""

    log_level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)

    # Handler console
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)

    # Formatter
    if settings.LOG_FORMAT == "json":
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
    else:
        formatter = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )

    console_handler.setFormatter(formatter)

    # Root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    root_logger.addHandler(console_handler)

    # Réduire le verbosity des loggers externes
    logging.getLogger("uvicorn").setLevel(logging.WARNING)
    logging.getLogger("fastapi").setLevel(logging.WARNING)
    logging.getLogger("transformers").setLevel(logging.WARNING)
