"""
Clases base abstractas para el sistema de gestión de workflows de agentes.

Este módulo define las interfaces base que deben implementar todos los
conectores y agentes del sistema para garantizar la interoperabilidad.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional


class BaseConnector(ABC):
    """
    Clase abstracta base para todos los conectores de datos.
    
    Los conectores son responsables de establecer conexiones con fuentes
    de datos externas (bases de datos, APIs, archivos, etc.) y ejecutar
    operaciones sobre ellas.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Inicializa el conector con la configuración proporcionada.
        
        Args:
            config: Diccionario con la configuración específica del conector
        """
        self.config = config
        self.connection = None
    
    @abstractmethod
    def connect(self) -> bool:
        """
        Establece la conexión con la fuente de datos.
        
        Returns:
            bool: True si la conexión fue exitosa, False en caso contrario
        """
        pass
    
    @abstractmethod
    def execute(self, query: str, params: Optional[Dict[str, Any]] = None) -> Any:
        """
        Ejecuta una operación en la fuente de datos conectada.
        
        Args:
            query: Consulta o comando a ejecutar
            params: Parámetros opcionales para la consulta
            
        Returns:
            Any: Resultado de la operación ejecutada
        """
        pass
    
    def disconnect(self) -> None:
        """
        Cierra la conexión con la fuente de datos.
        Implementación por defecto que puede ser sobrescrita.
        """
        if self.connection:
            self.connection = None


class BaseAgent(ABC):
    """
    Clase abstracta base para todos los agentes de procesamiento.
    
    Los agentes son unidades de procesamiento que toman datos de entrada,
    realizan algún tipo de transformación o análisis, y producen datos de salida.
    """
    
    def __init__(self, name: str, config: Dict[str, Any]):
        """
        Inicializa el agente con nombre y configuración.
        
        Args:
            name: Identificador único del agente
            config: Configuración específica del agente
        """
        self.name = name
        self.config = config
        self.connectors = {}
    
    @abstractmethod
    def execute(self, data: Any, task: Optional[str] = None) -> Any:
        """
        Ejecuta el procesamiento principal del agente.
        
        Args:
            data: Datos de entrada para procesar
            task: Tarea específica a realizar (opcional)
            
        Returns:
            Any: Resultado del procesamiento
        """
        pass
    
    def add_connector(self, name: str, connector: BaseConnector) -> None:
        """
        Añade un conector al agente para acceso a datos externos.
        
        Args:
            name: Nombre identificador del conector
            connector: Instancia del conector
        """
        self.connectors[name] = connector
    
    def get_connector(self, name: str) -> Optional[BaseConnector]:
        """
        Obtiene un conector específico por nombre.
        
        Args:
            name: Nombre del conector
            
        Returns:
            BaseConnector: Instancia del conector o None si no existe
        """
        return self.connectors.get(name)


class WorkflowStep:
    """
    Representa un paso individual en el workflow.
    """
    
    def __init__(self, agent_name: str, task: Optional[str] = None, 
                 params: Optional[Dict[str, Any]] = None):
        """
        Inicializa un paso del workflow.
        
        Args:
            agent_name: Nombre del agente a ejecutar
            task: Tarea específica a realizar
            params: Parámetros adicionales para el paso
        """
        self.agent_name = agent_name
        self.task = task
        self.params = params or {}