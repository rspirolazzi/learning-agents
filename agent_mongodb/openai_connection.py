import os
from typing import Optional, List, Dict, Any
from openai import OpenAI
import tiktoken
from dotenv import load_dotenv
import logging
import json
from datetime import datetime

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OpenAIConnection:
    """
    Clase Singleton para manejar la conexión con OpenAI API.
    Proporciona métodos para interactuar con ChatGPT y otros modelos de OpenAI.
    """
    
    _instance: Optional['OpenAIConnection'] = None
    _client: Optional[OpenAI] = None
    
    def __new__(cls) -> 'OpenAIConnection':
        """
        Implementación del patrón Singleton.
        Retorna la misma instancia si ya existe.
        """
        if cls._instance is None:
            cls._instance = super(OpenAIConnection, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self) -> None:
        """
        Inicializa la configuración de OpenAI cargando las variables de entorno.
        """
        # Cargar variables de entorno
        load_dotenv()
        
        self._api_key = os.getenv('OPENAI_API_KEY')
        self._model = os.getenv('OPENAI_MODEL', 'gpt-3.5-turbo')
        self._max_tokens = int(os.getenv('OPENAI_MAX_TOKENS', 1000))
        self._temperature = float(os.getenv('OPENAI_TEMPERATURE', 0.7))
        
        if not self._api_key:
            logger.error("OPENAI_API_KEY no encontrada en las variables de entorno")
            raise ValueError("OPENAI_API_KEY es requerida")
        
        logger.info("Configuración de OpenAI inicializada")
    
    def connect(self) -> bool:
        """
        Establece la conexión con OpenAI API.
        
        Returns:
            bool: True si la conexión es exitosa, False en caso contrario.
        """
        try:
            if self._client is None:
                self._client = OpenAI(api_key=self._api_key)
                
                # Verificar la conexión haciendo una llamada simple
                response = self._client.models.list()
                logger.info("Conexión exitosa con OpenAI API")
                return True
                
        except Exception as e:
            logger.error(f"Error al conectar con OpenAI: {e}")
            self._client = None
            return False
    
    def get_client(self) -> Optional[OpenAI]:
        """
        Retorna el cliente de OpenAI.
        Si no hay conexión, intenta conectar primero.
        
        Returns:
            OpenAI: Instancia del cliente o None si no se pudo conectar.
        """
        if self._client is None:
            if not self.connect():
                return None
        return self._client
    
    def chat_completion(
        self, 
        messages: List[Dict[str, str]], 
        model: Optional[str] = None,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        stream: bool = False
    ) -> Optional[Dict[str, Any]]:
        """
        Realiza una llamada de chat completion a OpenAI.
        
        Args:
            messages: Lista de mensajes en formato [{"role": "user", "content": "texto"}]
            model: Modelo a usar (opcional, usa el configurado por defecto)
            max_tokens: Máximo número de tokens (opcional)
            temperature: Temperatura para la generación (opcional)
            stream: Si debe transmitir la respuesta en tiempo real
            
        Returns:
            Dict con la respuesta de OpenAI o None si hay error.
        """
        client = self.get_client()
        if client is None:
            return None
        
        try:
            response = client.chat.completions.create(
                model=model or self._model,
                messages=messages,
                max_tokens=max_tokens or self._max_tokens,
                temperature=temperature if temperature is not None else self._temperature,
                stream=stream
            )
            
            if stream:
                return response  # Retorna el generador para streaming
            else:
                # Convertir a diccionario para facilitar el uso
                return {
                    "id": response.id,
                    "object": response.object,
                    "created": response.created,
                    "model": response.model,
                    "choices": [
                        {
                            "index": choice.index,
                            "message": {
                                "role": choice.message.role,
                                "content": choice.message.content
                            },
                            "finish_reason": choice.finish_reason
                        }
                        for choice in response.choices
                    ],
                    "usage": {
                        "prompt_tokens": response.usage.prompt_tokens,
                        "completion_tokens": response.usage.completion_tokens,
                        "total_tokens": response.usage.total_tokens
                    }
                }
                
        except Exception as e:
            logger.error(f"Error en chat completion: {e}")
            return None
    
    def simple_chat(self, message: str, system_prompt: Optional[str] = None) -> Optional[str]:
        """
        Método simplificado para enviar un mensaje y recibir una respuesta.
        
        Args:
            message: Mensaje del usuario
            system_prompt: Prompt del sistema (opcional)
            
        Returns:
            str: Respuesta de ChatGPT o None si hay error.
        """
        messages = []
        
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        messages.append({"role": "user", "content": message})
        
        response = self.chat_completion(messages)
        
        if response and response.get("choices"):
            return response["choices"][0]["message"]["content"]
        
        return None
    
    def count_tokens(self, text: str, model: Optional[str] = None) -> int:
        """
        Cuenta el número de tokens en un texto.
        
        Args:
            text: Texto a analizar
            model: Modelo para el cual contar tokens
            
        Returns:
            int: Número de tokens
        """
        try:
            encoding = tiktoken.encoding_for_model(model or self._model)
            return len(encoding.encode(text))
        except Exception as e:
            logger.error(f"Error al contar tokens: {e}")
            return 0
    
    def get_available_models(self) -> Optional[List[str]]:
        """
        Obtiene la lista de modelos disponibles.
        
        Returns:
            List[str]: Lista de nombres de modelos disponibles.
        """
        client = self.get_client()
        if client is None:
            return None
        
        try:
            models = client.models.list()
            return [model.id for model in models.data]
        except Exception as e:
            logger.error(f"Error al obtener modelos: {e}")
            return None
    
    def chat_with_history(
        self, 
        message: str, 
        conversation_history: List[Dict[str, str]], 
        system_prompt: Optional[str] = None
    ) -> tuple[Optional[str], List[Dict[str, str]]]:
        """
        Mantiene una conversación con historial.
        
        Args:
            message: Nuevo mensaje del usuario
            conversation_history: Historial de la conversación
            system_prompt: Prompt del sistema (opcional)
            
        Returns:
            tuple: (respuesta, historial_actualizado)
        """
        messages = []
        
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        # Agregar historial
        messages.extend(conversation_history)
        
        # Agregar nuevo mensaje
        messages.append({"role": "user", "content": message})
        
        response = self.chat_completion(messages)
        
        if response and response.get("choices"):
            assistant_message = response["choices"][0]["message"]["content"]
            
            # Actualizar historial
            new_history = conversation_history.copy()
            new_history.append({"role": "user", "content": message})
            new_history.append({"role": "assistant", "content": assistant_message})
            
            return assistant_message, new_history
        
        return None, conversation_history
    
    def generate_embedding(self, text: str, model: str = "text-embedding-ada-002") -> Optional[List[float]]:
        """
        Genera embeddings para un texto.
        
        Args:
            text: Texto para generar embedding
            model: Modelo de embedding a usar
            
        Returns:
            List[float]: Vector de embedding o None si hay error
        """
        client = self.get_client()
        if client is None:
            return None
        
        try:
            response = client.embeddings.create(
                model=model,
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            logger.error(f"Error al generar embedding: {e}")
            return None
    
    def get_usage_stats(self) -> Dict[str, Any]:
        """
        Retorna estadísticas de uso configuradas.
        
        Returns:
            Dict: Configuración actual de la instancia
        """
        return {
            "model": self._model,
            "max_tokens": self._max_tokens,
            "temperature": self._temperature,
            "connected": self._client is not None
        }
    
    @classmethod
    def reset_instance(cls) -> None:
        """
        Método para resetear la instancia singleton (útil para testing).
        """
        cls._instance = None


# Funciones de conveniencia
def get_openai_connection() -> OpenAIConnection:
    """
    Función de conveniencia para obtener la instancia singleton de OpenAI.
    
    Returns:
        OpenAIConnection: Instancia singleton de la conexión.
    """
    return OpenAIConnection()


def ask_chatgpt(message: str, system_prompt: Optional[str] = None) -> Optional[str]:
    """
    Función de conveniencia para hacer una pregunta simple a ChatGPT.
    
    Args:
        message: Pregunta o mensaje
        system_prompt: Contexto del sistema (opcional)
        
    Returns:
        str: Respuesta de ChatGPT
    """
    connection = get_openai_connection()
    return connection.simple_chat(message, system_prompt)


def start_conversation(system_prompt: Optional[str] = None) -> List[Dict[str, str]]:
    """
    Inicia una nueva conversación.
    
    Args:
        system_prompt: Prompt del sistema para la conversación
        
    Returns:
        List: Historial de conversación inicializado
    """
    return []


def continue_conversation(
    message: str, 
    history: List[Dict[str, str]], 
    system_prompt: Optional[str] = None
) -> tuple[Optional[str], List[Dict[str, str]]]:
    """
    Continúa una conversación existente.
    
    Args:
        message: Nuevo mensaje
        history: Historial de la conversación
        system_prompt: Prompt del sistema (opcional)
        
    Returns:
        tuple: (respuesta, historial_actualizado)
    """
    connection = get_openai_connection()
    return connection.chat_with_history(message, history, system_prompt)