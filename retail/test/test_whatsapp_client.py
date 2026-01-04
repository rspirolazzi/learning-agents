"""
Tests para el cliente de WhatsApp
"""
import pytest
import asyncio
import json
import os
import sys
from unittest.mock import AsyncMock, MagicMock, patch

# Agregar el directorio raíz del proyecto al path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

# Agregar el directorio tools al path para importar el módulo
tools_path = os.path.join(project_root, 'tools')
sys.path.insert(0, tools_path)

from whatsapp_client import WhatsAppClient, create_whatsapp_client


class TestWhatsAppClient:
    """Pruebas para la clase WhatsAppClient"""
    
    @pytest.fixture
    def mock_env_vars(self):
        """Mock de las variables de entorno necesarias"""
        with patch.dict(os.environ, {
            'META_ACCESS_TOKEN': 'test_token',
            'PHONE_NUMBER_ID': 'test_phone_id',
            'WEBHOOK_VERIFY_TOKEN': 'test_verify_token',
            'BUSINESS_ACCOUNT_ID': 'test_business_id',
            'WEBSOCKET_URL': 'wss://test.example.com'
        }):
            yield
    
    @pytest.fixture
    def client(self, mock_env_vars):
        """Fixture que crea un cliente de prueba"""
        return WhatsAppClient()
    
    def test_client_initialization(self, client):
        """Prueba la inicialización correcta del cliente"""
        assert client.access_token == 'test_token'
        assert client.phone_number_id == 'test_phone_id'
        assert client.webhook_verify_token == 'test_verify_token'
        assert client.business_account_id == 'test_business_id'
        assert not client.is_connected
        assert client.websocket is None
    
    def test_missing_credentials(self):
        """Prueba que se lance error cuando faltan credenciales"""
        # Crear un mock temporal del método load_dotenv y del entorno
        with patch('whatsapp_client.load_dotenv') as mock_load_dotenv:
            with patch.dict(os.environ, {}, clear=True):
                # Asegurar que load_dotenv no carga nada
                mock_load_dotenv.return_value = None
                
                with pytest.raises(ValueError) as excinfo:
                    WhatsAppClient()
                
                assert "Variables de entorno faltantes" in str(excinfo.value)
    
    def test_set_message_handler(self, client):
        """Prueba el establecimiento del manejador de mensajes"""
        def test_handler(data):
            pass
        
        client.set_message_handler(test_handler)
        assert client.message_handler == test_handler
    
    @pytest.mark.asyncio
    async def test_connect_success(self, client):
        """Prueba conexión exitosa"""
        # Crear un mock websocket
        mock_websocket = AsyncMock()
        mock_websocket.__aiter__ = AsyncMock(return_value=iter([]))
        
        # Mock del módulo websockets
        with patch('whatsapp_client.websockets') as mock_websockets:
            # Configurar el mock para que websockets.connect retorne el mock_websocket
            mock_websockets.connect = AsyncMock(return_value=mock_websocket)
            
            # Mock para evitar el bucle infinito
            with patch.object(client, '_listen_for_messages', return_value=None):
                await client.connect()
            
            assert client.is_connected
            assert client.websocket == mock_websocket
            mock_websockets.connect.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_connect_failure(self, client):
        """Prueba manejo de errores en la conexión"""
        # Mock del módulo websockets para que falle
        with patch('whatsapp_client.websockets') as mock_websockets:
            mock_websockets.connect = AsyncMock(side_effect=Exception("Connection failed"))
            
            with pytest.raises(Exception) as excinfo:
                await client.connect()
            
            assert "Connection failed" in str(excinfo.value)
            assert not client.is_connected
    
    @pytest.mark.asyncio
    async def test_process_whatsapp_message(self, client):
        """Prueba el procesamiento de mensajes de WhatsApp"""
        test_data = {
            'entry': [{
                'changes': [{
                    'field': 'messages',
                    'value': {
                        'messages': [{
                            'from': '1234567890',
                            'type': 'text',
                            'id': 'msg_123',
                            'text': {'body': 'Hola mundo'}
                        }]
                    }
                }]
            }]
        }
        
        handler_called = False
        received_data = None
        
        def test_handler(data):
            nonlocal handler_called, received_data
            handler_called = True
            received_data = data
        
        client.set_message_handler(test_handler)
        await client._process_message(test_data)
        
        assert handler_called
        assert received_data == test_data
    
    @pytest.mark.asyncio
    async def test_send_message(self, client):
        """Prueba el envío de mensajes"""
        mock_websocket = AsyncMock()
        client.websocket = mock_websocket
        client.is_connected = True
        
        await client.send_message("1234567890", "Hola mundo")
        
        mock_websocket.send.assert_called_once()
        call_args = mock_websocket.send.call_args[0][0]
        sent_data = json.loads(call_args)
        
        assert sent_data['messaging_product'] == 'whatsapp'
        assert sent_data['to'] == '1234567890'
        assert sent_data['type'] == 'text'
        assert sent_data['text']['body'] == 'Hola mundo'
    
    @pytest.mark.asyncio
    async def test_send_message_not_connected(self, client):
        """Prueba envío de mensaje sin conexión"""
        client.is_connected = False
        
        with pytest.raises(Exception) as excinfo:
            await client.send_message("1234567890", "Hola mundo")
        
        assert "No hay conexión activa" in str(excinfo.value)
    
    @pytest.mark.asyncio
    async def test_disconnect(self, client):
        """Prueba la desconexión"""
        mock_websocket = AsyncMock()
        client.websocket = mock_websocket
        client.is_connected = True
        
        await client.disconnect()
        
        mock_websocket.close.assert_called_once()
        assert not client.is_connected


class TestUtilityFunctions:
    """Pruebas para las funciones de utilidad"""
    
    @patch.dict(os.environ, {
        'META_ACCESS_TOKEN': 'test_token',
        'PHONE_NUMBER_ID': 'test_phone_id',
        'WEBHOOK_VERIFY_TOKEN': 'test_verify_token',
        'BUSINESS_ACCOUNT_ID': 'test_business_id'
    })
    def test_create_whatsapp_client(self):
        """Prueba la función de creación del cliente"""
        client = create_whatsapp_client()
        assert isinstance(client, WhatsAppClient)
        assert client.access_token == 'test_token'


# Función para ejecutar las pruebas manualmente
async def run_manual_tests():
    """
    Ejecuta pruebas manuales con datos reales (requiere configuración real)
    """
    print("Iniciando pruebas manuales...")
    
    try:
        # Crear cliente
        client = create_whatsapp_client()
        print("✅ Cliente creado exitosamente")
        
        # Configurar manejador de mensajes
        def message_handler(data):
            print(f"📩 Mensaje recibido: {json.dumps(data, indent=2)}")
        
        client.set_message_handler(message_handler)
        print("✅ Manejador de mensajes configurado")
        
        # Intentar conexión (comentado para evitar conexión real en tests)
        # await client.connect()
        print("⚠️  Conexión real comentada para las pruebas")
        
        print("✅ Todas las pruebas manuales completadas")
        
    except Exception as e:
        print(f"❌ Error en pruebas manuales: {e}")


if __name__ == "__main__":
    # Ejecutar pruebas con pytest
    print("Para ejecutar las pruebas automatizadas, usa: pytest test_whatsapp_client.py")
    print("Para pruebas manuales, descomenta la línea siguiente:")
    # asyncio.run(run_manual_tests())