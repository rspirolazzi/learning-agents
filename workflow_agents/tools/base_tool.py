"""
Clase base para herramientas de agentes IA
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

class ToolParameter(BaseModel):
    """Modelo para parámetros de herramientas"""
    name: str = Field(..., description="Nombre del parámetro")
    type: str = Field(..., description="Tipo del parámetro")
    description: str = Field(..., description="Descripción del parámetro")
    required: bool = Field(default=True, description="Si el parámetro es requerido")
    default: Any = Field(default=None, description="Valor por defecto")

class ToolResult(BaseModel):
    """Modelo para el resultado de una herramienta"""
    success: bool = Field(..., description="Indica si la operación fue exitosa")
    data: Any = Field(default=None, description="Datos resultado de la operación")
    error_message: Optional[str] = Field(default=None, description="Mensaje de error si aplica")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Metadatos adicionales")

class BaseTool(ABC):
    """Clase base para todas las herramientas"""
    
    def __init__(self, name: str, description: str = ""):
        self.name = name
        self.description = description
        self.parameters = self._define_parameters()
    
    @abstractmethod
    def _define_parameters(self) -> List[ToolParameter]:
        """Define los parámetros que acepta la herramienta"""
        pass
    
    @abstractmethod
    async def execute(self, **kwargs) -> ToolResult:
        """
        Ejecuta la herramienta con los parámetros dados
        
        Args:
            **kwargs: Parámetros para la ejecución
            
        Returns:
            ToolResult: Resultado de la ejecución
        """
        pass
    
    def validate_parameters(self, **kwargs) -> bool:
        """Valida que los parámetros proporcionados sean correctos"""
        for param in self.parameters:
            if param.required and param.name not in kwargs:
                raise ValueError(f"Parámetro requerido '{param.name}' no proporcionado")
        return True
    
    def get_parameter_schema(self) -> Dict[str, Any]:
        """Retorna el esquema de parámetros en formato JSON Schema"""
        properties = {}
        required = []
        
        for param in self.parameters:
            properties[param.name] = {
                "type": param.type,
                "description": param.description
            }
            if param.default is not None:
                properties[param.name]["default"] = param.default
            if param.required:
                required.append(param.name)
        
        return {
            "type": "object",
            "properties": properties,
            "required": required
        }
    
    def __str__(self) -> str:
        return f"{self.__class__.__name__}(name='{self.name}', description='{self.description}')"
    
    def __repr__(self) -> str:
        return self.__str__()