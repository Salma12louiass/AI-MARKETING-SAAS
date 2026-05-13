"""
Configuration du logging structuré
"""

import logging
import json
import sys
from pathlib import Path
from datetime import datetime


class JSONFormatter(logging.Formatter):
    """Formateur JSON pour les logs"""

    def format(self, record: logging.LogRecord) -> str:
        """Formate un log en JSON

        Args:
            record: Log record

        Returns:
            JSON string
        """
        log_data = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
            'module': record.module,
            'function': record.funcName,
            'line': record.lineno
        }

        # Ajouter les champs extras
        if hasattr(record, 'extra'):
            log_data.update(record.extra)

        # Ajouter les infos d'exception si présentes
        if record.exc_info:
            log_data['exception'] = self.formatException(record.exc_info)

        return json.dumps(log_data)


def setup_logging(
    level: str = 'INFO',
    log_format: str = 'text',
    log_file: str = None
) -> None:
    """Configure le logging

    Args:
        level: Niveau de log (DEBUG, INFO, WARNING, ERROR)
        log_format: Format des logs ('text' ou 'json')
        log_file: Fichier de log optionnel
    """
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, level.upper()))

    # Handler console
    console_handler = logging.StreamHandler(sys.stdout)

    if log_format == 'json':
        console_handler.setFormatter(JSONFormatter())
    else:
        console_handler.setFormatter(
            logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
        )

    root_logger.addHandler(console_handler)

    # Handler fichier optionnel
    if log_file:
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(JSONFormatter())
        root_logger.addHandler(file_handler)


def get_logger(name: str) -> logging.Logger:
    """Retourne un logger

    Args:
        name: Nom du logger

    Returns:
        Logger instance
    """
    return logging.getLogger(name)
