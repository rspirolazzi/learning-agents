"""
OpenAI/DeepSeek Connection Module

Este módulo proporciona una conexión singleton a la API de OpenAI/DeepSeek
utilizando el SDK oficial de OpenAI. Compatible con diferentes proveedores
que implementan la API compatible con OpenAI.
"""

import os
import logging
from typing import Optional, Dict, Any, List, Union
from openai import OpenAI
from openai.types.chat import ChatCompletion
from dotenv import load_dotenv
import httpx

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Cargar variables de entorno
load_dotenv()


class OpenAIConnection:
    """
    Clase singleton para manejar la conexión a OpenAI/DeepSeek API
    """
    _instance: Optional['OpenAIConnection'] = None
    _client: Optional[OpenAI] = None

    def __new__(cls) -> 'OpenAIConnection':
        """
        Implementa el patrón singleton
        """
        if cls._instance is None:
            cls._instance = super(OpenAIConnection, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        """
        Inicializa la conexión si no existe
        """
        if self._client is None:
            self._connect()

    def _connect(self) -> None:
        """
        Establece la conexión a la API usando variables de entorno
        """
        try:
            # Obtener configuración de variables de entorno
            api_key = os.getenv('OPENAI_API_KEY')
            base_url = os.getenv('OPENAI_BASE_URL', 'https://api.openai.com/v1')
            organization = os.getenv('OPENAI_ORGANIZATION')
            project = os.getenv('OPENAI_PROJECT')
            
            # Configuración de timeout
            timeout = float(os.getenv('OPENAI_TIMEOUT', '60.0'))
            max_retries = int(os.getenv('OPENAI_MAX_RETRIES', '3'))
            
            if not api_key:
                raise ValueError("OPENAI_API_KEY no está configurada en las variables de entorno")
            
            logger.info(f"Conectando a API: {base_url}")
            
            # Configurar cliente HTTP con timeout personalizado
            http_client = httpx.Client(
                timeout=httpx.Timeout(timeout),
                follow_redirects=True
            )
            
            # Crear cliente OpenAI
            client_kwargs = {
                'api_key': api_key,
                'base_url': base_url,
                'http_client': http_client,
                'max_retries': max_retries
            }
            
            # Agregar organización y proyecto si están configurados
            if organization:
                client_kwargs['organization'] = organization
            if project:
                client_kwargs['project'] = project
            
            self._client = OpenAI(**client_kwargs)
            
            # Verificar conexión con una llamada simple
            self._test_connection()
            
            logger.info("Conexión a API establecida exitosamente")
            
        except Exception as e:
            logger.error(f"Error al conectar a la API: {e}")
            raise

    def _test_connection(self) -> None:
        """
        Prueba la conexión con una llamada simple a la API
        """
        try:
            # Intentar obtener la lista de modelos como test
            models = self._client.models.list()
            logger.info(f"Conexión verificada. Modelos disponibles: {len(models.data)}")
        except Exception as e:
            logger.warning(f"No se pudo verificar la conexión obteniendo modelos: {e}")
            # No lanzamos excepción aquí porque algunos proveedores pueden no soportar /models

    def get_client(self) -> OpenAI:
        """
        Retorna el cliente OpenAI
        
        Returns:
            OpenAI: Cliente de OpenAI
        """
        if self._client is None:
            self._connect()
        return self._client

    def chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        stream: bool = False,
        **kwargs
    ) -> Union[ChatCompletion, Any]:
        """
        Realiza una llamada de chat completion
        
        Args:
            messages: Lista de mensajes del chat
            model: Modelo a usar (si no se especifica, usa el de .env)
            temperature: Temperatura para la generación
            max_tokens: Máximo número de tokens
            stream: Si hacer streaming de la respuesta
            **kwargs: Argumentos adicionales para la API
            
        Returns:
            ChatCompletion o generator si stream=True
        """
        try:
            client = self.get_client()
            
            # Usar modelo por defecto de variables de entorno si no se especifica
            if model is None:
                model = os.getenv('OPENAI_MODEL', 'gpt-3.5-turbo')
            
            # Usar temperatura por defecto si no se especifica
            if temperature is None:
                temperature = float(os.getenv('OPENAI_TEMPERATURE', '0.7'))
            
            # Usar max_tokens por defecto si no se especifica
            if max_tokens is None:
                max_tokens_env = os.getenv('OPENAI_MAX_TOKENS')
                if max_tokens_env:
                    max_tokens = int(max_tokens_env)
            
            # Preparar argumentos
            completion_kwargs = {
                'model': model,
                'messages': messages,
                'temperature': temperature,
                'stream': stream,
                **kwargs
            }
            
            # Agregar max_tokens solo si está especificado
            if max_tokens:
                completion_kwargs['max_tokens'] = max_tokens
            
            logger.info(f"Realizando chat completion con modelo: {model}")
            
            response = client.chat.completions.create(**completion_kwargs)
            
            if not stream:
                logger.info(f"Chat completion completado. Tokens usados: {response.usage.total_tokens if response.usage else 'N/A'}")
            
            return response
            
        except Exception as e:
            logger.error(f"Error en chat completion: {e}")
            raise

    def simple_chat(
        self,
        prompt: str,
        system_message: Optional[str] = None,
        model: Optional[str] = None,
        **kwargs
    ) -> str:
        """
        Método de conveniencia para chat simple
        
        Args:
            prompt: El prompt del usuario
            system_message: Mensaje del sistema (opcional)
            model: Modelo a usar
            **kwargs: Argumentos adicionales
            
        Returns:
            str: Respuesta del modelo
        """
        messages = []
        
        if system_message:
            messages.append({"role": "system", "content": system_message})
        
        messages.append({"role": "user", "content": prompt})
        
        response = self.chat_completion(messages=messages, model=model, **kwargs)
        
        return response.choices[0].message.content

    def get_available_models(self) -> List[str]:
        """
        Obtiene la lista de modelos disponibles
        
        Returns:
            List[str]: Lista de IDs de modelos disponibles
        """
        try:
            client = self.get_client()
            models = client.models.list()
            return [model.id for model in models.data]
        except Exception as e:
            logger.warning(f"No se pudieron obtener los modelos: {e}")
            return []

    def get_model_info(self, model_id: str) -> Dict[str, Any]:
        """
        Obtiene información de un modelo específico
        
        Args:
            model_id: ID del modelo
            
        Returns:
            Dict: Información del modelo
        """
        try:
            client = self.get_client()
            model = client.models.retrieve(model_id)
            return model.model_dump()
        except Exception as e:
            logger.error(f"Error obteniendo información del modelo {model_id}: {e}")
            raise

    def health_check(self) -> Dict[str, Any]:
        """
        Realiza un chequeo de salud de la conexión
        
        Returns:
            Dict: Información del estado de la conexión
        """
        try:
            if self._client is None:
                return {
                    'status': 'unhealthy',
                    'connected': False,
                    'error': 'Cliente no inicializado'
                }
            
            # Intentar una llamada simple
            models = self.get_available_models()
            
            return {
                'status': 'healthy',
                'connected': True,
                'base_url': os.getenv('OPENAI_BASE_URL', 'https://api.openai.com/v1'),
                'model_count': len(models),
                'default_model': os.getenv('OPENAI_MODEL', 'gpt-3.5-turbo')
            }
        except Exception as e:
            return {
                'status': 'unhealthy',
                'connected': False,
                'error': str(e)
            }

    def close_connection(self) -> None:
        """
        Cierra la conexión HTTP
        """
        if self._client and hasattr(self._client, '_client'):
            if hasattr(self._client._client, 'close'):
                self._client._client.close()
                logger.info("Conexión HTTP cerrada")


# Instancia global del singleton
openai_connection = OpenAIConnection()


def get_openai_client() -> OpenAI:
    """
    Función de conveniencia para obtener el cliente OpenAI
    
    Returns:
        OpenAI: Cliente de OpenAI
    """
    return openai_connection.get_client()


def chat_completion(
    messages: List[Dict[str, str]],
    model: Optional[str] = None,
    **kwargs
) -> ChatCompletion:
    """
    Función de conveniencia para chat completion
    
    Args:
        messages: Lista de mensajes del chat
        model: Modelo a usar
        **kwargs: Argumentos adicionales
        
    Returns:
        ChatCompletion: Respuesta de la API
    """
    return openai_connection.chat_completion(messages=messages, model=model, **kwargs)


def simple_chat(
    prompt: str,
    system_message: Optional[str] = None,
    model: Optional[str] = None,
    **kwargs
) -> str:
    """
    Función de conveniencia para chat simple
    
    Args:
        prompt: El prompt del usuario
        system_message: Mensaje del sistema (opcional)
        model: Modelo a usar
        **kwargs: Argumentos adicionales
        
    Returns:
        str: Respuesta del modelo
    """
    return openai_connection.simple_chat(
        prompt=prompt,
        system_message=system_message,
        model=model,
        **kwargs
    )


# Configuraciones específicas para diferentes proveedores
class ProviderConfigs:
    """
    Configuraciones predefinidas para diferentes proveedores de API
    """
    
    OPENAI = {
        'base_url': 'https://api.openai.com/v1',
        'default_model': 'gpt-4'
    }
    
    DEEPSEEK = {
        'base_url': 'https://api.deepseek.com/v1',
        'default_model': 'deepseek-chat'
    }
    
    ANTHROPIC_COMPATIBLE = {
        'base_url': 'https://api.anthropic.com/v1',
        'default_model': 'claude-3-sonnet-20240229'
    }
    
    LOCAL_OLLAMA = {
        'base_url': 'http://localhost:11434/v1',
        'default_model': 'llama2'
    }


# Ejemplo de uso
if __name__ == "__main__":
    try:
        # Health check
        health = openai_connection.health_check()
        print(f"Estado de salud: {health}")
        
        if health['connected']:
            # Ejemplo de chat simple
            response = simple_chat(
                prompt="Hola, ¿cómo estás?",
                system_message="Eres un asistente útil y amigable."
            )
            print(f"Respuesta: {response}")
            
            # Ejemplo de chat con múltiples mensajes
            messages = [
                {"role": "system", "content": "Eres un experto en programación Python."},
                {"role": "user", "content": "¿Cómo implemento un patrón singleton en Python?"}
            ]
            
            completion = chat_completion(messages=messages)
            print(f"Respuesta del experto: {completion.choices[0].message.content}")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        # Cerrar conexión al finalizar
        openai_connection.close_connection()