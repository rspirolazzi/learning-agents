"""
Backend de la aplicación Streamlit para ChatGPT.
Maneja toda la lógica de conexión con OpenAI y gestión de conversaciones en dos bases de datos separadas.
"""

import streamlit as st
from openai_connection import OpenAIConnection, get_openai_connection
from dual_database_connection import get_chats_collection, get_cliente_collection, get_dual_database_connection
from typing import List, Dict, Any, Optional
import logging
from datetime import datetime
import json
import uuid

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ChatBackend:
    """
    Backend para manejar la lógica de chat con OpenAI y persistencia en dos bases de datos:
    - Base de datos de clientes (para queries de negocio)
    - Base de datos de chats (para conversaciones con ChatGPT, incluyendo tokens y costos)
    """
    
    def __init__(self):
        """Inicializa el backend del chat con conexiones duales."""
        self.openai_conn = None
        self.conversations_collection = None
        self.clients_collection = None
        self.dual_db_conn = None
        self._initialize_connections()
    
    def _initialize_connections(self) -> bool:
        """
        Inicializa las conexiones a OpenAI y ambas bases de datos MongoDB.
        
        Returns:
            bool: True si las conexiones son exitosas
        """
        try:
            # Inicializar OpenAI
            self.openai_conn = get_openai_connection()
            if not self.openai_conn.connect():
                logger.error("No se pudo conectar a OpenAI")
                return False
            
            # Inicializar conexión dual a MongoDB
            try:
                self.dual_db_conn = get_dual_database_connection()
                
                # Obtener colecciones de ambas bases de datos
                self.conversations_collection = get_chats_collection('conversations')
                self.clients_collection = get_cliente_collection('clients')
                
                if self.dual_db_conn.connect():
                    logger.info("✅ Conexiones duales a MongoDB establecidas:")
                    logger.info(f"   - Chats DB: {self.dual_db_conn._database_chats_name}")
                    logger.info(f"   - Cliente DB: {self.dual_db_conn._database_cliente_name}")
                else:
                    logger.warning("⚠️ MongoDB no disponible")
                    
            except Exception as e:
                logger.warning(f"MongoDB no disponible: {e}")
                self.conversations_collection = None
                self.clients_collection = None
            
            logger.info("✅ Backend inicializado correctamente")
            return True
            
        except Exception as e:
            logger.error(f"Error inicializando backend: {e}")
            return False
    
    def is_ready(self) -> bool:
        """
        Verifica si el backend está listo para usar.
        
        Returns:
            bool: True si está listo
        """
        return self.openai_conn is not None and self.openai_conn.get_client() is not None
    
    def get_available_models(self) -> List[str]:
        """
        Obtiene la lista de modelos disponibles de OpenAI.
        
        Returns:
            List[str]: Lista de modelos disponibles
        """
        try:
            if not self.is_ready():
                return ["gpt-3.5-turbo", "gpt-4"]  # Fallback
            
            models = self.openai_conn.get_available_models()
            if models:
                # Filtrar solo modelos de chat
                chat_models = [m for m in models if 'gpt' in m.lower()]
                return sorted(chat_models) if chat_models else ["gpt-3.5-turbo", "gpt-4"]
            else:
                return ["gpt-3.5-turbo", "gpt-4"]
                
        except Exception as e:
            logger.error(f"Error obteniendo modelos: {e}")
            return ["gpt-3.5-turbo", "gpt-4"]
    
    def send_message(
        self, 
        message: str, 
        conversation_history: List[Dict[str, str]], 
        model: str = "gpt-3.5-turbo",
        temperature: float = 0.7,
        max_tokens: int = 1000,
        system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Envía un mensaje a ChatGPT y obtiene la respuesta.
        
        Args:
            message: Mensaje del usuario
            conversation_history: Historial de la conversación
            model: Modelo de OpenAI a usar
            temperature: Temperatura para la generación
            max_tokens: Máximo número de tokens
            system_prompt: Prompt del sistema (opcional)
            
        Returns:
            Dict: Resultado con la respuesta y metadatos incluyendo tokens y costos
        """
        try:
            if not self.is_ready():
                return {
                    "success": False,
                    "error": "Backend no está listo. Verifica la conexión a OpenAI.",
                    "response": None,
                    "usage": None,
                    "estimated_cost": 0.0
                }
            
            # Construir los mensajes
            messages = []
            
            # Agregar prompt del sistema si existe
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            
            # Agregar historial de conversación
            messages.extend(conversation_history)
            
            # Agregar nuevo mensaje del usuario
            messages.append({"role": "user", "content": message})
            
            # Realizar la llamada a OpenAI
            response = self.openai_conn.chat_completion(
                messages=messages,
                model=model,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            if response and response.get("choices"):
                assistant_message = response["choices"][0]["message"]["content"]
                usage = response.get("usage", {})
                
                # Calcular costo estimado
                estimated_cost = self.estimate_cost(usage, model)
                
                return {
                    "success": True,
                    "response": assistant_message,
                    "usage": usage,
                    "model": response.get("model", model),
                    "estimated_cost": estimated_cost,
                    "error": None
                }
            else:
                return {
                    "success": False,
                    "error": "No se recibió respuesta válida de OpenAI",
                    "response": None,
                    "usage": None,
                    "estimated_cost": 0.0
                }
                
        except Exception as e:
            logger.error(f"Error enviando mensaje: {e}")
            return {
                "success": False,
                "error": f"Error interno: {str(e)}",
                "response": None,
                "usage": None,
                "estimated_cost": 0.0
            }
    
    def count_tokens(self, text: str, model: str = "gpt-3.5-turbo") -> int:
        """
        Cuenta los tokens en un texto.
        
        Args:
            text: Texto a analizar
            model: Modelo para el conteo
            
        Returns:
            int: Número de tokens
        """
        try:
            if self.openai_conn:
                return self.openai_conn.count_tokens(text, model)
            else:
                # Estimación aproximada: ~4 caracteres por token
                return len(text) // 4
        except Exception as e:
            logger.error(f"Error contando tokens: {e}")
            return len(text) // 4
    
    def estimate_cost(self, usage: Dict[str, int], model: str = "gpt-3.5-turbo") -> float:
        """
        Estima el costo de la llamada a la API.
        
        Args:
            usage: Diccionario con información de uso de tokens
            model: Modelo utilizado
            
        Returns:
            float: Costo estimado en USD
        """
        # Precios actualizados (octubre 2025)
        pricing = {
            "gpt-3.5-turbo": {"input": 0.0015, "output": 0.002},  # por 1K tokens
            "gpt-4": {"input": 0.03, "output": 0.06},
            "gpt-4-turbo": {"input": 0.01, "output": 0.03},
            "gpt-4o": {"input": 0.005, "output": 0.015},
            "gpt-4o-mini": {"input": 0.00015, "output": 0.0006}
        }
        
        model_key = "gpt-3.5-turbo"  # Default
        for key in pricing.keys():
            if key in model.lower():
                model_key = key
                break
        
        if usage and model_key in pricing:
            input_cost = (usage.get("prompt_tokens", 0) / 1000) * pricing[model_key]["input"]
            output_cost = (usage.get("completion_tokens", 0) / 1000) * pricing[model_key]["output"]
            return round(input_cost + output_cost, 6)
        
        return 0.0
    
    def save_conversation(
        self, 
        session_id: str, 
        conversation_history: List[Dict[str, str]], 
        metadata: Dict[str, Any] = None
    ) -> bool:
        """
        Guarda la conversación en la base de datos de chats con información detallada.
        
        Args:
            session_id: ID de la sesión
            conversation_history: Historial de la conversación
            metadata: Metadatos adicionales
            
        Returns:
            bool: True si se guardó exitosamente
        """
        try:
            if self.conversations_collection is None:
                logger.warning("MongoDB (chats) no disponible, no se puede guardar la conversación")
                return False
            
            # Calcular estadísticas de la conversación
            total_tokens = 0
            total_cost = 0.0
            message_count = len(conversation_history)
            
            # Contar tokens y calcular costo total
            for msg in conversation_history:
                tokens = self.count_tokens(msg.get("content", ""), metadata.get("model", "gpt-3.5-turbo"))
                total_tokens += tokens
            
            # Si hay información de usage en metadata, usarla
            if metadata and "last_usage" in metadata:
                total_cost = self.estimate_cost(metadata["last_usage"], metadata.get("model", "gpt-3.5-turbo"))
            
            conversation_doc = {
                "session_id": session_id,
                "messages": conversation_history,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
                "statistics": {
                    "message_count": message_count,
                    "total_tokens": total_tokens,
                    "estimated_total_cost": total_cost,
                    "user_messages": len([m for m in conversation_history if m.get("role") == "user"]),
                    "assistant_messages": len([m for m in conversation_history if m.get("role") == "assistant"])
                },
                "configuration": {
                    "model": metadata.get("model", "gpt-3.5-turbo"),
                    "temperature": metadata.get("temperature", 0.7),
                    "max_tokens": metadata.get("max_tokens", 1000),
                    "system_prompt": metadata.get("system_prompt", "")
                },
                "metadata": metadata or {}
            }
            
            # Usar upsert para actualizar si ya existe
            self.conversations_collection.replace_one(
                {"session_id": session_id},
                conversation_doc,
                upsert=True
            )
            
            logger.info(f"💾 Conversación guardada - Sesión: {session_id}")
            logger.info(f"   📊 Mensajes: {message_count}, Tokens: {total_tokens}, Costo: ${total_cost:.6f}")
            return True
            
        except Exception as e:
            logger.error(f"Error guardando conversación: {e}")
            return False
    
    def load_conversation(self, session_id: str) -> List[Dict[str, str]]:
        """
        Carga una conversación desde la base de datos de chats.
        
        Args:
            session_id: ID de la sesión
            
        Returns:
            List[Dict]: Historial de la conversación
        """
        try:
            if self.conversations_collection is None:
                return []
            
            conversation = self.conversations_collection.find_one({"session_id": session_id})
            
            if conversation:
                logger.info(f"📂 Conversación cargada para sesión: {session_id}")
                return conversation.get("messages", [])
            else:
                logger.info(f"🔍 No se encontró conversación para sesión: {session_id}")
                return []
                
        except Exception as e:
            logger.error(f"Error cargando conversación: {e}")
            return []
    
    def get_conversation_stats(self, conversation_history: List[Dict[str, str]]) -> Dict[str, Any]:
        """
        Obtiene estadísticas de la conversación actual.
        
        Args:
            conversation_history: Historial de la conversación
            
        Returns:
            Dict: Estadísticas de la conversación
        """
        try:
            if not conversation_history:
                return {
                    "total_messages": 0,
                    "user_messages": 0,
                    "assistant_messages": 0,
                    "total_tokens": 0,
                    "estimated_cost": 0.0
                }
            
            user_messages = len([msg for msg in conversation_history if msg["role"] == "user"])
            assistant_messages = len([msg for msg in conversation_history if msg["role"] == "assistant"])
            
            # Calcular tokens totales
            total_text = " ".join([msg["content"] for msg in conversation_history])
            total_tokens = self.count_tokens(total_text)
            
            # Estimar costo (aproximado)
            estimated_cost = self.estimate_cost({"prompt_tokens": total_tokens, "completion_tokens": 0}, "gpt-3.5-turbo")
            
            return {
                "total_messages": len(conversation_history),
                "user_messages": user_messages,
                "assistant_messages": assistant_messages,
                "total_tokens": total_tokens,
                "estimated_cost": estimated_cost
            }
            
        except Exception as e:
            logger.error(f"Error calculando estadísticas: {e}")
            return {}
    
    def clear_conversation(self, session_id: str) -> bool:
        """
        Limpia una conversación de la base de datos de chats.
        
        Args:
            session_id: ID de la sesión
            
        Returns:
            bool: True si se limpió exitosamente
        """
        try:
            if self.conversations_collection is None:
                return True  # No hay nada que limpiar
            
            result = self.conversations_collection.delete_one({"session_id": session_id})
            
            if result.deleted_count > 0:
                logger.info(f"🗑️ Conversación eliminada para sesión: {session_id}")
                return True
            else:
                logger.info(f"🔍 No se encontró conversación para eliminar: {session_id}")
                return True
                
        except Exception as e:
            logger.error(f"Error eliminando conversación: {e}")
            return False
    
    def get_client_data(self, client_id: str) -> Optional[Dict[str, Any]]:
        """
        Obtiene datos de un cliente desde la base de datos de clientes.
        
        Args:
            client_id: ID del cliente
            
        Returns:
            Dict: Datos del cliente o None si no se encuentra
        """
        try:
            if self.clients_collection is None:
                logger.warning("Base de datos de clientes no disponible")
                return None
            
            client = self.clients_collection.find_one({"client_id": client_id})
            
            if client:
                # Convertir ObjectId a string si existe
                if "_id" in client:
                    client["_id"] = str(client["_id"])
                logger.info(f"👤 Cliente encontrado: {client_id}")
                return client
            else:
                logger.info(f"🔍 Cliente no encontrado: {client_id}")
                return None
                
        except Exception as e:
            logger.error(f"Error obteniendo datos del cliente: {e}")
            return None
    
    def query_cliente_database(self, collection_name: str, query: Dict[str, Any], limit: int = 10) -> List[Dict[str, Any]]:
        """
        Realiza una consulta en la base de datos de clientes.
        
        Args:
            collection_name: Nombre de la colección
            query: Query de MongoDB
            limit: Límite de resultados
            
        Returns:
            List: Resultados de la consulta
        """
        try:
            if self.dual_db_conn is None:
                logger.warning("Conexión dual no disponible")
                return []
            
            collection = self.dual_db_conn.get_cliente_collection(collection_name)
            if collection is None:
                logger.warning(f"Colección '{collection_name}' no encontrada en base de clientes")
                return []
            
            results = list(collection.find(query).limit(limit))
            
            # Convertir ObjectIds a strings
            for result in results:
                if "_id" in result:
                    result["_id"] = str(result["_id"])
            
            logger.info(f"📋 Query ejecutada en '{collection_name}': {len(results)} resultados")
            return results
            
        except Exception as e:
            logger.error(f"Error ejecutando query: {e}")
            return []
    
    def get_database_info(self) -> Dict[str, Any]:
        """
        Obtiene información sobre ambas bases de datos.
        
        Returns:
            Dict: Información de las bases de datos
        """
        try:
            if self.dual_db_conn:
                return self.dual_db_conn.get_database_info()
            else:
                return {
                    "connected": False,
                    "cliente_db": {"name": "No disponible", "collections": []},
                    "chats_db": {"name": "No disponible", "collections": []}
                }
        except Exception as e:
            logger.error(f"Error obteniendo información de bases de datos: {e}")
            return {}


# Instancia global del backend (singleton-like)
_backend_instance = None

def get_chat_backend() -> ChatBackend:
    """
    Obtiene la instancia del backend de chat (patrón singleton).
    
    Returns:
        ChatBackend: Instancia del backend
    """
    global _backend_instance
    
    if _backend_instance is None:
        _backend_instance = ChatBackend()
    
    return _backend_instance


# Funciones de utilidad para Streamlit
def initialize_session_state():
    """Inicializa el estado de la sesión de Streamlit."""
    if "session_id" not in st.session_state:
        st.session_state.session_id = str(uuid.uuid4())
    
    if "conversation_history" not in st.session_state:
        st.session_state.conversation_history = []
    
    if "backend" not in st.session_state:
        st.session_state.backend = get_chat_backend()


def format_message_for_display(message: Dict[str, str]) -> str:
    """
    Formatea un mensaje para mostrar en Streamlit.
    
    Args:
        message: Mensaje con role y content
        
    Returns:
        str: Mensaje formateado
    """
    role_emoji = {
        "user": "👤",
        "assistant": "🤖",
        "system": "⚙️"
    }
    
    emoji = role_emoji.get(message["role"], "💬")
    return f"{emoji} **{message['role'].title()}**: {message['content']}"