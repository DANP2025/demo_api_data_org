# Configuración de la aplicación
import os
from typing import Optional

class Config:
    # Configuración de la API
    FOOTBALL_API_KEY: Optional[str] = os.getenv('FOOTBALL_API_KEY')
    FOOTBALL_API_URL: str = "https://api.football-data.org/v4"
    
    # Configuración de la base de datos
    DATABASE_PATH: str = "football_data.db"
    
    # Configuración de Streamlit
    PAGE_TITLE: str = "Dashboard Fútbol Argentino"
    PAGE_ICON: str = "⚽"
    LAYOUT: str = "wide"
    
    # Límites de la API
    API_REQUEST_DELAY: float = 1.0  # segundos entre peticiones
    MAX_RETRIES: int = 3
    
    # Cache settings
    CACHE_TTL: int = 300  # segundos (5 minutos)
    
    @classmethod
    def validate_api_key(cls) -> bool:
        """Validar que la API key esté configurada"""
        return cls.FOOTBALL_API_KEY is not None and cls.FOOTBALL_API_KEY != ""
    
    @classmethod
    def get_api_key(cls) -> str:
        """Obtener la API key"""
        if not cls.validate_api_key():
            raise ValueError("La API key de football-data.org no está configurada. " +
                           "Establezca la variable de entorno FOOTBALL_API_KEY o " +
                           "modifique el archivo config.py")
        return cls.FOOTBALL_API_KEY
