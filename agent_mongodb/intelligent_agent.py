"""
Integración completa: MongoDB + OpenAI
Este archivo demuestra cómo usar ambos servicios juntos para crear un agente inteligente.
"""

from mongodb_connection import get_collection, get_database
from openai_connection import ask_chatgpt, get_openai_connection, continue_conversation, start_conversation
import logging
from datetime import datetime
import json
from typing import List, Dict, Any, Optional

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class IntelligentAgent:
    """
    Agente inteligente que combina MongoDB para almacenamiento y OpenAI para procesamiento de lenguaje.
    """
    
    def __init__(self, agent_name: str = "AgenteMongoDB"):
        self.agent_name = agent_name
        self.conversations_collection = get_collection('conversations')
        self.knowledge_collection = get_collection('knowledge_base')
        self.openai_conn = get_openai_connection()
        
        # Verificar conexiones
        if not self._verify_connections():
            raise ConnectionError("No se pudieron establecer las conexiones necesarias")
    
    def _verify_connections(self) -> bool:
        """Verifica que las conexiones a MongoDB y OpenAI estén funcionando."""
        try:
            # Verificar MongoDB
            if self.conversations_collection is None:
                logger.error("No se pudo conectar a MongoDB")
                return False
            
            # Verificar OpenAI
            if not self.openai_conn.connect():
                logger.error("No se pudo conectar a OpenAI")
                return False
            
            logger.info("✅ Conexiones verificadas exitosamente")
            return True
            
        except Exception as e:
            logger.error(f"Error verificando conexiones: {e}")
            return False
    
    def save_conversation(self, user_id: str, messages: List[Dict[str, str]], metadata: Dict[str, Any] = None) -> str:
        """
        Guarda una conversación en MongoDB.
        
        Args:
            user_id: ID del usuario
            messages: Lista de mensajes de la conversación
            metadata: Información adicional (opcional)
            
        Returns:
            str: ID de la conversación guardada
        """
        try:
            conversation_doc = {
                "user_id": user_id,
                "agent_name": self.agent_name,
                "messages": messages,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
                "metadata": metadata or {}
            }
            
            result = self.conversations_collection.insert_one(conversation_doc)
            conversation_id = str(result.inserted_id)
            
            logger.info(f"Conversación guardada con ID: {conversation_id}")
            return conversation_id
            
        except Exception as e:
            logger.error(f"Error guardando conversación: {e}")
            return None
    
    def load_conversation(self, conversation_id: str) -> Optional[Dict[str, Any]]:
        """
        Carga una conversación desde MongoDB.
        
        Args:
            conversation_id: ID de la conversación
            
        Returns:
            Dict: Datos de la conversación o None si no se encuentra
        """
        try:
            from bson import ObjectId
            conversation = self.conversations_collection.find_one({"_id": ObjectId(conversation_id)})
            
            if conversation:
                # Convertir ObjectId a string para serialización
                conversation["_id"] = str(conversation["_id"])
                logger.info(f"Conversación cargada: {conversation_id}")
                return conversation
            else:
                logger.warning(f"Conversación no encontrada: {conversation_id}")
                return None
                
        except Exception as e:
            logger.error(f"Error cargando conversación: {e}")
            return None
    
    def get_user_conversations(self, user_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Obtiene las conversaciones de un usuario.
        
        Args:
            user_id: ID del usuario
            limit: Número máximo de conversaciones a retornar
            
        Returns:
            List: Lista de conversaciones del usuario
        """
        try:
            conversations = list(
                self.conversations_collection
                .find({"user_id": user_id})
                .sort("created_at", -1)
                .limit(limit)
            )
            
            # Convertir ObjectIds a strings
            for conv in conversations:
                conv["_id"] = str(conv["_id"])
            
            logger.info(f"Encontradas {len(conversations)} conversaciones para usuario {user_id}")
            return conversations
            
        except Exception as e:
            logger.error(f"Error obteniendo conversaciones: {e}")
            return []
    
    def save_knowledge(self, topic: str, content: str, source: str = "user", metadata: Dict[str, Any] = None) -> str:
        """
        Guarda conocimiento en la base de datos.
        
        Args:
            topic: Tema del conocimiento
            content: Contenido del conocimiento
            source: Fuente del conocimiento
            metadata: Información adicional
            
        Returns:
            str: ID del conocimiento guardado
        """
        try:
            # Generar embedding del contenido
            embedding = self.openai_conn.generate_embedding(content)
            
            knowledge_doc = {
                "topic": topic,
                "content": content,
                "source": source,
                "embedding": embedding,
                "created_at": datetime.utcnow(),
                "metadata": metadata or {}
            }
            
            result = self.knowledge_collection.insert_one(knowledge_doc)
            knowledge_id = str(result.inserted_id)
            
            logger.info(f"Conocimiento guardado con ID: {knowledge_id}")
            return knowledge_id
            
        except Exception as e:
            logger.error(f"Error guardando conocimiento: {e}")
            return None
    
    def search_knowledge(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Busca conocimiento relevante usando embeddings.
        
        Args:
            query: Consulta de búsqueda
            limit: Número máximo de resultados
            
        Returns:
            List: Conocimiento relevante encontrado
        """
        try:
            # Generar embedding de la consulta
            query_embedding = self.openai_conn.generate_embedding(query)
            
            if not query_embedding:
                # Fallback: búsqueda por texto
                knowledge = list(
                    self.knowledge_collection
                    .find({"$text": {"$search": query}})
                    .limit(limit)
                )
            else:
                # Aquí podrías implementar búsqueda por similaridad de vectores
                # Por simplicidad, usamos búsqueda por texto
                knowledge = list(
                    self.knowledge_collection
                    .find({"content": {"$regex": query, "$options": "i"}})
                    .limit(limit)
                )
            
            # Convertir ObjectIds a strings
            for item in knowledge:
                item["_id"] = str(item["_id"])
            
            logger.info(f"Encontrado {len(knowledge)} elementos de conocimiento para: {query}")
            return knowledge
            
        except Exception as e:
            logger.error(f"Error buscando conocimiento: {e}")
            return []
    
    def intelligent_chat(self, user_id: str, message: str, use_knowledge: bool = True) -> Dict[str, Any]:
        """
        Chat inteligente que usa conocimiento almacenado y guarda la conversación.
        
        Args:
            user_id: ID del usuario
            message: Mensaje del usuario
            use_knowledge: Si debe usar la base de conocimiento
            
        Returns:
            Dict: Respuesta del agente con metadatos
        """
        try:
            # Buscar conocimiento relevante si está habilitado
            relevant_knowledge = []
            if use_knowledge:
                relevant_knowledge = self.search_knowledge(message, limit=3)
            
            # Construir contexto
            system_prompt = f"""Eres {self.agent_name}, un asistente inteligente que ayuda a los usuarios.
            Tienes acceso a una base de conocimiento y puedes recordar conversaciones anteriores."""
            
            if relevant_knowledge:
                knowledge_context = "\n".join([
                    f"- {item['topic']}: {item['content']}" 
                    for item in relevant_knowledge
                ])
                system_prompt += f"\n\nConocimiento relevante:\n{knowledge_context}"
            
            # Obtener conversaciones anteriores del usuario
            previous_conversations = self.get_user_conversations(user_id, limit=1)
            conversation_history = []
            
            if previous_conversations:
                # Usar la última conversación como contexto
                last_conversation = previous_conversations[0]
                conversation_history = last_conversation.get("messages", [])[-6:]  # Últimos 6 mensajes
            
            # Generar respuesta
            response, updated_history = continue_conversation(
                message, 
                conversation_history, 
                system_prompt
            )
            
            if response:
                # Guardar la conversación actualizada
                conversation_id = self.save_conversation(
                    user_id, 
                    updated_history,
                    {
                        "used_knowledge": len(relevant_knowledge) > 0,
                        "knowledge_items": len(relevant_knowledge),
                        "response_length": len(response)
                    }
                )
                
                return {
                    "response": response,
                    "conversation_id": conversation_id,
                    "knowledge_used": relevant_knowledge,
                    "success": True
                }
            else:
                return {
                    "response": "Lo siento, no pude procesar tu mensaje en este momento.",
                    "conversation_id": None,
                    "knowledge_used": [],
                    "success": False
                }
                
        except Exception as e:
            logger.error(f"Error en chat inteligente: {e}")
            return {
                "response": "Ocurrió un error interno. Por favor intenta de nuevo.",
                "conversation_id": None,
                "knowledge_used": [],
                "success": False,
                "error": str(e)
            }
    
    def learn_from_conversation(self, conversation_id: str) -> bool:
        """
        Extrae conocimiento de una conversación y lo guarda en la base de conocimiento.
        
        Args:
            conversation_id: ID de la conversación
            
        Returns:
            bool: True si se extrajo conocimiento exitosamente
        """
        try:
            conversation = self.load_conversation(conversation_id)
            if not conversation:
                return False
            
            # Extraer información relevante usando ChatGPT
            messages_text = "\n".join([
                f"{msg['role']}: {msg['content']}" 
                for msg in conversation["messages"]
            ])
            
            extraction_prompt = f"""Analiza la siguiente conversación y extrae información útil que pueda ser guardada como conocimiento:

{messages_text}

Responde en formato JSON con la siguiente estructura:
{{
    "topics": ["tema1", "tema2"],
    "key_information": ["información1", "información2"],
    "extractable_knowledge": [
        {{"topic": "tema", "content": "contenido"}}
    ]
}}"""
            
            analysis = ask_chatgpt(extraction_prompt)
            
            if analysis:
                try:
                    # Intentar parsear la respuesta como JSON
                    knowledge_data = json.loads(analysis)
                    
                    # Guardar el conocimiento extraído
                    for item in knowledge_data.get("extractable_knowledge", []):
                        self.save_knowledge(
                            topic=item["topic"],
                            content=item["content"],
                            source="conversation_analysis",
                            metadata={
                                "conversation_id": conversation_id,
                                "extracted_at": datetime.utcnow().isoformat()
                            }
                        )
                    
                    logger.info(f"Conocimiento extraído de conversación {conversation_id}")
                    return True
                    
                except json.JSONDecodeError:
                    logger.warning("No se pudo parsear el análisis como JSON")
                    return False
            
            return False
            
        except Exception as e:
            logger.error(f"Error extrayendo conocimiento: {e}")
            return False
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Obtiene estadísticas del agente.
        
        Returns:
            Dict: Estadísticas del agente
        """
        try:
            total_conversations = self.conversations_collection.count_documents({})
            total_knowledge = self.knowledge_collection.count_documents({})
            
            # Estadísticas por usuario
            pipeline = [
                {"$group": {"_id": "$user_id", "count": {"$sum": 1}}},
                {"$sort": {"count": -1}},
                {"$limit": 5}
            ]
            top_users = list(self.conversations_collection.aggregate(pipeline))
            
            return {
                "total_conversations": total_conversations,
                "total_knowledge_items": total_knowledge,
                "top_users": top_users,
                "agent_name": self.agent_name
            }
            
        except Exception as e:
            logger.error(f"Error obteniendo estadísticas: {e}")
            return {}


# Funciones de conveniencia
def create_agent(agent_name: str = "AgenteMongoDB") -> IntelligentAgent:
    """
    Crea una nueva instancia del agente inteligente.
    
    Args:
        agent_name: Nombre del agente
        
    Returns:
        IntelligentAgent: Instancia del agente
    """
    return IntelligentAgent(agent_name)


def quick_chat(user_id: str, message: str, agent_name: str = "AgenteMongoDB") -> str:
    """
    Función rápida para chatear con el agente.
    
    Args:
        user_id: ID del usuario
        message: Mensaje del usuario
        agent_name: Nombre del agente
        
    Returns:
        str: Respuesta del agente
    """
    agent = create_agent(agent_name)
    result = agent.intelligent_chat(user_id, message)
    return result.get("response", "Error en la respuesta")