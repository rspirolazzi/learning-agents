"""import asyncio
import json
import os
import sys

# Agregar el directorio raíz del proyecto al path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

# Agregar el directorio tools al path para importar el módulo
tools_path = os.path.join(project_root, 'tools')
sys.path.insert(0, tools_path)

from whatsapp_client import create_whatsapp_client de uso del cliente de WhatsApp
"""
import asyncio
import json
import os
import sys

# Agregar el directorio tools al path para importar el módulo
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))

from tools.whatsapp_client import create_whatsapp_client


async def example_usage():
    """Ejemplo completo de uso del cliente"""
    
    # Crear cliente
    client = create_whatsapp_client()
    
    # Configurar manejador personalizado para mensajes
    def custom_message_handler(data):
        """Manejador personalizado que procesa mensajes de diferentes tipos"""
        print("=" * 50)
        print("MENSAJE RECIBIDO:")
        print("=" * 50)
        
        # Si es un mensaje de WhatsApp
        if 'entry' in data:
            for entry in data['entry']:
                if 'changes' in entry:
                    for change in entry['changes']:
                        if change.get('field') == 'messages':
                            process_whatsapp_message(change['value'])
        
        # Mostrar datos completos
        print(f"Datos completos: {json.dumps(data, indent=2)}")
        print("=" * 50)
    
    def process_whatsapp_message(message_data):
        """Procesa específicamente mensajes de WhatsApp"""
        if 'messages' in message_data:
            for message in message_data['messages']:
                sender = message.get('from')
                message_type = message.get('type')
                message_id = message.get('id')
                timestamp = message.get('timestamp')
                
                print(f"📱 Remitente: {sender}")
                print(f"🔖 Tipo: {message_type}")
                print(f"🆔 ID: {message_id}")
                print(f"⏰ Timestamp: {timestamp}")
                
                # Procesar según el tipo de mensaje
                if message_type == 'text':
                    text_content = message.get('text', {}).get('body', '')
                    print(f"💬 Texto: {text_content}")
                    
                    # Responder automáticamente a ciertos mensajes
                    asyncio.create_task(auto_respond(client, sender, text_content))
                    
                elif message_type == 'image':
                    image_info = message.get('image', {})
                    print(f"🖼️  Imagen ID: {image_info.get('id')}")
                    print(f"📏 Tamaño: {image_info.get('mime_type')}")
                    
                elif message_type == 'audio':
                    audio_info = message.get('audio', {})
                    print(f"🎵 Audio ID: {audio_info.get('id')}")
                    
                elif message_type == 'video':
                    video_info = message.get('video', {})
                    print(f"🎥 Video ID: {video_info.get('id')}")
                    
                elif message_type == 'document':
                    doc_info = message.get('document', {})
                    print(f"📄 Documento: {doc_info.get('filename')}")
                    print(f"📋 Tipo: {doc_info.get('mime_type')}")
    
    async def auto_respond(client, sender, text):
        """Respuesta automática basada en el contenido del mensaje"""
        text_lower = text.lower()
        
        if 'hola' in text_lower or 'hello' in text_lower:
            response = "¡Hola! 👋 ¿En qué puedo ayudarte?"
        elif 'ayuda' in text_lower or 'help' in text_lower:
            response = "Estoy aquí para ayudarte. Puedes enviarme cualquier mensaje y te responderé."
        elif 'gracias' in text_lower or 'thanks' in text_lower:
            response = "¡De nada! 😊 ¿Hay algo más en lo que pueda ayudarte?"
        else:
            response = f"Recibí tu mensaje: '{text}'. ¡Gracias por escribir!"
        
        try:
            await client.send_message(sender, response)
            print(f"✅ Respuesta enviada a {sender}: {response}")
        except Exception as e:
            print(f"❌ Error al enviar respuesta: {e}")
    
    # Configurar el manejador
    client.set_message_handler(custom_message_handler)
    
    try:
        print("🚀 Iniciando cliente de WhatsApp...")
        print("📋 Configuración cargada desde .env")
        print("🔗 Conectando a Meta Business API...")
        
        # Conectar y mantener la conexión
        await client.connect()
        
    except KeyboardInterrupt:
        print("\n⏹️  Deteniendo cliente por interrupción del usuario...")
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        print("🔌 Cerrando conexión...")
        await client.disconnect()
        print("✅ Cliente desconectado correctamente")


if __name__ == "__main__":
    print("WhatsApp Client - Ejemplo de Uso")
    print("=" * 40)
    print("Presiona Ctrl+C para detener el cliente")
    print("=" * 40)
    
    # Ejecutar el ejemplo
    asyncio.run(example_usage())