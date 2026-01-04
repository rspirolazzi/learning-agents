"""
Módulo de conexión a OpenAI
Proporciona el cliente configurado para interactuar con la API de OpenAI
"""

import os
from openai import OpenAI
from dotenv import load_dotenv
from typing import Optional

# Cargar variables de entorno
load_dotenv()

class OpenAIConnection:
    """Clase para manejar la conexión con OpenAI"""
    
    def __init__(self):
        self._client = None
        self._model = None
        self._base_url = None
        self._api_key = None
        self._max_tokens = None
        self._temperature = None
        
    def _load_config(self):
        """Carga la configuración desde variables de entorno"""
        self._base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
        self._api_key = os.getenv("OPENAI_API_KEY")
        self._model = os.getenv("OPENAI_MODEL", "gpt-4-turbo-preview")
        self._max_tokens = int(os.getenv("MAX_TOKENS", "4000"))
        self._temperature = float(os.getenv("TEMPERATURE", "0.7"))
        
        if not self._api_key:
            raise ValueError("OPENAI_API_KEY no está configurada en las variables de entorno")
    
    def get_client(self) -> OpenAI:
        """
        Retorna el cliente de OpenAI configurado
        
        Returns:
            OpenAI: Cliente configurado para la API de OpenAI
        """
        if self._client is None:
            self._load_config()
            self._client = OpenAI(
                api_key=self._api_key,
                base_url=self._base_url
            )
        return self._client
    
    @property
    def model(self) -> str:
        """Retorna el modelo configurado"""
        if self._model is None:
            self._load_config()
        return self._model
    
    @property
    def max_tokens(self) -> int:
        """Retorna el número máximo de tokens configurado"""
        if self._max_tokens is None:
            self._load_config()
        return self._max_tokens
    
    @property
    def temperature(self) -> float:
        """Retorna la temperatura configurada"""
        if self._temperature is None:
            self._load_config()
        return self._temperature
    
    def test_connection(self) -> bool:
        """
        Prueba la conexión con OpenAI
        
        Returns:
            bool: True si la conexión es exitosa, False en caso contrario
        """
        try:
            client = self.get_client()
            # Hacer una prueba simple con el modelo configurado
            response = client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": "test"}],
                max_tokens=10
            )
            return True
        except Exception as e:
            print(f"Error al probar la conexión: {e}")
            return False

# Instancia global para uso en toda la aplicación
_openai_connection = OpenAIConnection()

# Exportar las funciones/propiedades más usadas para compatibilidad
client = _openai_connection.get_client()
model = _openai_connection.model

# Exportar la instancia completa para casos avanzados
openai_connection = _openai_connection