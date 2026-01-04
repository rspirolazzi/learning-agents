"""
Clase base para agentes IA
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
import json

class AgentResponse(BaseModel):
    """Modelo para la respuesta de un agente"""
    content: str = Field(..., description="Contenido de la respuesta")
    success: bool = Field(default=True, description="Indica si la operación fue exitosa")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Metadatos adicionales")
    error_message: Optional[str] = Field(default=None, description="Mensaje de error si aplica")

class BaseAgent(ABC):
    """Clase base para todos los agentes IA"""
    
    def __init__(self, name: str, description: str = "", config: Dict[str, Any] = None):
        self.name = name
        self.description = description
        self.config = config or {}
        self.history: List[Dict[str, Any]] = []
    
    @abstractmethod
    async def process(self, input_data: str, context: Dict[str, Any] = None) -> AgentResponse:
        """
        Procesa la entrada y retorna una respuesta
        
        Args:
            input_data: Datos de entrada para procesar
            context: Contexto adicional para el procesamiento
            
        Returns:
            AgentResponse: Respuesta del agente
        """
        pass
    
    def add_to_history(self, input_data: str, response: AgentResponse, context: Dict[str, Any] = None):
        """Agrega una interacción al historial"""
        self.history.append({
            "input": input_data,
            "response": response.model_dump(),
            "context": context or {},
            "timestamp": __import__('datetime').datetime.now().isoformat()
        })
    
    def get_history(self) -> List[Dict[str, Any]]:
        """Retorna el historial de interacciones"""
        return self.history
    
    def clear_history(self):
        """Limpia el historial de interacciones"""
        self.history.clear()
    
    def get_config(self, key: str, default: Any = None) -> Any:
        """Obtiene un valor de configuración"""
        return self.config.get(key, default)
    
    def update_config(self, updates: Dict[str, Any]):
        """Actualiza la configuración del agente"""
        self.config.update(updates)
    
    def __str__(self) -> str:
        return f"{self.__class__.__name__}(name='{self.name}', description='{self.description}')"
    
    def __repr__(self) -> str:
        return self.__str__()