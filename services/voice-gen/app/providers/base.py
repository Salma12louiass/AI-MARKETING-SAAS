from abc import ABC, abstractmethod
from typing import Any, Optional

class BaseProvider(ABC):
    """Classe abstraite pour tous les providers IA"""
    
    @abstractmethod
    def load(self) -> bool:
        """Charge le modèle"""
        pass
    
    @abstractmethod
    def is_loaded(self) -> bool:
        """Vérifie si le modèle est chargé"""
        pass
    
    @abstractmethod
    def unload(self) -> None:
        """Décharge le modèle"""
        pass