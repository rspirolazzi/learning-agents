"""
Clase base para conectores de agentes IA
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, AsyncGenerator
from pydantic import BaseModel, Field
import asyncio

class ConnectorConfig(BaseModel):
    """Configuración base para conectores"""
    name: str = Field(..., description="Nombre del conector")
    enabled: bool = Field(default=True, description="Si el conector está habilitado")
    retry_attempts: int = Field(default=3, description="Intentos de reconexión")
    timeout: float = Field(default=30.0, description="Timeout en segundos")

class ConnectorMessage(BaseModel):
    """Mensaje enviado/recibido por un conector"""
    id: str = Field(..., description="ID único del mensaje")
    content: Any = Field(..., description="Contenido del mensaje")
    source: str = Field(..., description="Fuente del mensaje")
    timestamp: str = Field(..., description="Timestamp del mensaje")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Metadatos adicionales")

class ConnectorStatus(BaseModel):
    """Estado del conector"""
    connected: bool = Field(..., description="Si está conectado")
    last_activity: Optional[str] = Field(default=None, description="Última actividad")
    error_count: int = Field(default=0, description="Número de errores")
    last_error: Optional[str] = Field(default=None, description="Último error")

class BaseConnector(ABC):
    """Clase base para todos los conectores"""
    
    def __init__(self, config: ConnectorConfig):
        self.config = config
        self.status = ConnectorStatus(connected=False)
        self._message_handlers: List[callable] = []
        self._running = False
    
    @abstractmethod
    async def connect(self) -> bool:
        """
        Establece la conexión
        
        Returns:
            bool: True si la conexión fue exitosa
        """
        pass
    
    @abstractmethod
    async def disconnect(self) -> bool:
        """
        Cierra la conexión
        
        Returns:
            bool: True si la desconexión fue exitosa
        """
        pass
    
    @abstractmethod
    async def send_message(self, message: ConnectorMessage) -> bool:
        """
        Envía un mensaje a través del conector
        
        Args:
            message: Mensaje a enviar
            
        Returns:
            bool: True si el envío fue exitoso
        """
        pass
    
    @abstractmethod
    async def receive_messages(self) -> AsyncGenerator[ConnectorMessage, None]:
        """
        Generador que recibe mensajes del conector
        
        Yields:
            ConnectorMessage: Mensajes recibidos
        """
        pass
    
    def add_message_handler(self, handler: callable):
        """Agrega un manejador de mensajes"""
        self._message_handlers.append(handler)
    
    def remove_message_handler(self, handler: callable):
        """Remueve un manejador de mensajes"""
        if handler in self._message_handlers:
            self._message_handlers.remove(handler)
    
    async def _process_message(self, message: ConnectorMessage):
        """Procesa un mensaje recibido llamando a todos los handlers"""
        for handler in self._message_handlers:
            try:
                if asyncio.iscoroutinefunction(handler):
                    await handler(message)
                else:
                    handler(message)
            except Exception as e:
                print(f"Error en handler de mensaje: {e}")
    
    async def start_listening(self):
        """Inicia el bucle de escucha de mensajes"""
        if not self.status.connected:
            await self.connect()
        
        self._running = True
        try:
            async for message in self.receive_messages():
                if not self._running:
                    break
                await self._process_message(message)
        except Exception as e:
            self.status.last_error = str(e)
            self.status.error_count += 1
            print(f"Error en listening loop: {e}")
    
    async def stop_listening(self):
        """Detiene el bucle de escucha"""
        self._running = False
        await self.disconnect()
    
    def get_status(self) -> ConnectorStatus:
        """Retorna el estado actual del conector"""
        return self.status
    
    def is_connected(self) -> bool:
        """Verifica si el conector está conectado"""
        return self.status.connected
    
    def __str__(self) -> str:
        return f"{self.__class__.__name__}(name='{self.config.name}', connected={self.status.connected})"
    
    def __repr__(self) -> str:
        return self.__str__()