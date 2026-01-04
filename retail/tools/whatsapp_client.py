"""
WhatsApp WebSocket Client para Meta Business API
"""
import os
import json
import asyncio
import websockets
import logging
from typing import Dict, Any, Optional, Callable
from dotenv import load_dotenv

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WhatsAppClient:
    """Cliente para conectarse a WhatsApp a través de Meta Business API usando WebSocket"""
    
    def __init__(self):
        # Cargar variables de entorno desde el directorio raíz del proyecto
        env_path = os.path.join(os.path.dirname(__file__), '..', '.env')
        load_dotenv(env_path)
        
        self.access_token = os.getenv('META_ACCESS_TOKEN')
        self.phone_number_id = os.getenv('PHONE_NUMBER_ID')
        self.webhook_verify_token = os.getenv('WEBHOOK_VERIFY_TOKEN')
        self.business_account_id = os.getenv('BUSINESS_ACCOUNT_ID')
        self.websocket_url = os.getenv('WEBSOCKET_URL', 'wss://graph.facebook.com/v18.0/webhooks')
        
        self.websocket = None
        self.is_connected = False
        self.message_handler: Optional[Callable] = None
        
        # Validar credenciales requeridas
        self._validate_credentials()
    
    def _validate_credentials(self):
        """Valida que todas las credenciales necesarias estén configuradas"""
        required_vars = [
            'META_ACCESS_TOKEN',
            'PHONE_NUMBER_ID',
            'WEBHOOK_VERIFY_TOKEN',
            'BUSINESS_ACCOUNT_ID'
        ]
        
        missing_vars = []
        for var in required_vars:
            if not os.getenv(var):
                missing_vars.append(var)
        
        if missing_vars:
            raise ValueError(f"Variables de entorno faltantes: {', '.join(missing_vars)}")
    
    def set_message_handler(self, handler: Callable[[Dict[str, Any]], None]):
        """
        Establece el manejador para los mensajes recibidos
        
        Args:
            handler: Función que procesará los mensajes recibidos
        """
        self.message_handler = handler
    
    async def connect(self):
        """Establece la conexión WebSocket"""
        try:
            headers = {
                'Authorization': f'Bearer {self.access_token}',
                'Content-Type': 'application/json'
            }
            
            logger.info(f"Conectando a {self.websocket_url}")
            self.websocket = await websockets.connect(
                self.websocket_url,
                extra_headers=headers
            )
            self.is_connected = True
            logger.info("Conectado exitosamente al WebSocket de Meta")
            
            # Iniciar el bucle de escucha
            await self._listen_for_messages()
            
        except Exception as e:
            logger.error(f"Error al conectar: {e}")
            self.is_connected = False
            raise
    
    async def _listen_for_messages(self):
        """Escucha mensajes entrantes del WebSocket"""
        try:
            async for message in self.websocket:
                try:
                    data = json.loads(message)
                    logger.info(f"Mensaje recibido: {data}")
                    
                    if self.message_handler:
                        await self._process_message(data)
                    
                except json.JSONDecodeError as e:
                    logger.error(f"Error al parsear mensaje JSON: {e}")
                except Exception as e:
                    logger.error(f"Error al procesar mensaje: {e}")
                    
        except websockets.exceptions.ConnectionClosed:
            logger.info("Conexión WebSocket cerrada")
            self.is_connected = False
        except Exception as e:
            logger.error(f"Error en el bucle de escucha: {e}")
            self.is_connected = False
    
    async def _process_message(self, data: Dict[str, Any]):
        """Procesa un mensaje recibido"""
        try:
            # Verificar si es un mensaje de WhatsApp
            if 'entry' in data:
                for entry in data['entry']:
                    if 'changes' in entry:
                        for change in entry['changes']:
                            if change.get('field') == 'messages':
                                await self._handle_whatsapp_message(change['value'])
            
            # Llamar al manejador personalizado
            if self.message_handler:
                if asyncio.iscoroutinefunction(self.message_handler):
                    await self.message_handler(data)
                else:
                    self.message_handler(data)
                    
        except Exception as e:
            logger.error(f"Error al procesar mensaje: {e}")
    
    async def _handle_whatsapp_message(self, message_data: Dict[str, Any]):
        """Maneja específicamente mensajes de WhatsApp"""
        try:
            if 'messages' in message_data:
                for message in message_data['messages']:
                    sender = message.get('from')
                    message_type = message.get('type')
                    message_id = message.get('id')
                    
                    logger.info(f"Mensaje de WhatsApp de {sender}, tipo: {message_type}, ID: {message_id}")
                    
                    # Procesar diferentes tipos de mensajes
                    if message_type == 'text':
                        text_content = message.get('text', {}).get('body', '')
                        logger.info(f"Mensaje de texto: {text_content}")
                    
        except Exception as e:
            logger.error(f"Error al manejar mensaje de WhatsApp: {e}")
    
    async def send_message(self, to: str, message: str, message_type: str = 'text'):
        """
        Envía un mensaje a través de la API de Meta
        
        Args:
            to: Número de teléfono del destinatario
            message: Contenido del mensaje
            message_type: Tipo de mensaje (text, image, etc.)
        """
        try:
            if not self.is_connected:
                raise Exception("No hay conexión activa")
            
            payload = {
                'messaging_product': 'whatsapp',
                'to': to,
                'type': message_type,
                message_type: {'body': message} if message_type == 'text' else message
            }
            
            await self.websocket.send(json.dumps(payload))
            logger.info(f"Mensaje enviado a {to}: {message}")
            
        except Exception as e:
            logger.error(f"Error al enviar mensaje: {e}")
            raise
    
    async def disconnect(self):
        """Cierra la conexión WebSocket"""
        if self.websocket:
            await self.websocket.close()
            self.is_connected = False
            logger.info("Conexión cerrada")
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.websocket:
            asyncio.create_task(self.disconnect())


# Función de utilidad para crear el cliente
def create_whatsapp_client() -> WhatsAppClient:
    """Crea una instancia del cliente de WhatsApp"""
    return WhatsAppClient()


# Ejemplo de uso
async def main():
    """Función principal de ejemplo"""
    
    def message_handler(data):
        """Manejador de ejemplo para mensajes"""
        print(f"Mensaje recibido: {json.dumps(data, indent=2)}")
    
    client = create_whatsapp_client()
    client.set_message_handler(message_handler)
    
    try:
        await client.connect()
    except KeyboardInterrupt:
        logger.info("Interrupción por usuario")
    except Exception as e:
        logger.error(f"Error: {e}")
    finally:
        await client.disconnect()


if __name__ == "__main__":
    asyncio.run(main())