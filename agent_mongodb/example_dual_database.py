"""
Ejemplo de uso del sistema dual de bases de datos.
Demuestra cómo usar la base de datos de clientes y la de chats por separado.
"""

from dual_database_connection import (
    get_dual_database_connection,
    get_cliente_collection,
    get_chats_collection,
    get_cliente_database,
    get_chats_database
)
from app_backend import get_chat_backend
import logging
from datetime import datetime

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def ejemplo_dual_database():
    """
    Ejemplo básico del sistema de bases de datos duales.
    """
    print("=== Ejemplo Sistema Dual de Bases de Datos ===")
    
    try:
        # Obtener conexión dual
        dual_conn = get_dual_database_connection()
        
        if dual_conn.connect():
            print("✅ Conexión dual establecida")
            
            # Mostrar información de ambas bases de datos
            db_info = dual_conn.get_database_info()
            print("\n📊 Información de Bases de Datos:")
            print(f"Cliente DB: {db_info['cliente_db']['name']}")
            print(f"  Colecciones: {db_info['cliente_db']['collections']}")
            print(f"Chats DB: {db_info['chats_db']['name']}")
            print(f"  Colecciones: {db_info['chats_db']['collections']}")
            
        else:
            print("❌ No se pudo establecer la conexión dual")
            
    except Exception as e:
        print(f"❌ Error: {e}")


def ejemplo_base_datos_clientes():
    """
    Ejemplo de uso de la base de datos de clientes.
    """
    print("\n=== Ejemplo Base de Datos de Clientes ===")
    
    try:
        # Obtener colección de clientes
        clients_collection = get_cliente_collection('clients')
        
        if clients_collection is not None:
            print("✅ Colección de clientes obtenida")
            
            # Ejemplo de datos de cliente
            cliente_ejemplo = {
                "client_id": "CLI_001",
                "nombre": "Empresa ABC",
                "email": "contacto@empresaabc.com",
                "telefono": "+1234567890",
                "direccion": "123 Calle Principal",
                "created_at": datetime.utcnow(),
                "activo": True,
                "plan": "premium"
            }
            
            # Insertar cliente de ejemplo (descomenta para probar)
            # result = clients_collection.insert_one(cliente_ejemplo)
            # print(f"📝 Cliente insertado con ID: {result.inserted_id}")
            
            # Contar clientes
            count = clients_collection.count_documents({})
            print(f"👥 Número de clientes: {count}")
            
            # Buscar clientes activos
            clientes_activos = list(clients_collection.find({"activo": True}).limit(5))
            print(f"✅ Clientes activos encontrados: {len(clientes_activos)}")
            
            for cliente in clientes_activos:
                print(f"  - {cliente.get('nombre', 'Sin nombre')} ({cliente.get('client_id', 'Sin ID')})")
                
        else:
            print("❌ No se pudo obtener la colección de clientes")
            
    except Exception as e:
        print(f"❌ Error trabajando con clientes: {e}")


def ejemplo_base_datos_chats():
    """
    Ejemplo de uso de la base de datos de chats.
    """
    print("\n=== Ejemplo Base de Datos de Chats ===")
    
    try:
        # Obtener colección de conversaciones
        conversations_collection = get_chats_collection('conversations')
        
        if conversations_collection is not None:
            print("✅ Colección de conversaciones obtenida")
            
            # Ejemplo de conversación con tokens y costos
            conversacion_ejemplo = {
                "session_id": "SESSION_001",
                "messages": [
                    {"role": "user", "content": "Hola, ¿cómo estás?"},
                    {"role": "assistant", "content": "¡Hola! Estoy muy bien, gracias por preguntar. ¿En qué puedo ayudarte hoy?"}
                ],
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
                "statistics": {
                    "message_count": 2,
                    "total_tokens": 45,
                    "estimated_total_cost": 0.000068,
                    "user_messages": 1,
                    "assistant_messages": 1
                },
                "configuration": {
                    "model": "gpt-3.5-turbo",
                    "temperature": 0.7,
                    "max_tokens": 1000,
                    "system_prompt": "Eres un asistente útil y amigable."
                },
                "metadata": {
                    "client_id": "CLI_001",
                    "last_usage": {
                        "prompt_tokens": 20,
                        "completion_tokens": 25,
                        "total_tokens": 45
                    },
                    "last_cost": 0.000068
                }
            }
            
            # Insertar conversación de ejemplo (descomenta para probar)
            # result = conversations_collection.insert_one(conversacion_ejemplo)
            # print(f"💬 Conversación insertada con ID: {result.inserted_id}")
            
            # Contar conversaciones
            count = conversations_collection.count_documents({})
            print(f"💬 Número de conversaciones: {count}")
            
            # Buscar conversaciones recientes
            conversaciones_recientes = list(
                conversations_collection
                .find()
                .sort("updated_at", -1)
                .limit(5)
            )
            
            print(f"🕒 Conversaciones recientes: {len(conversaciones_recientes)}")
            
            for conv in conversaciones_recientes:
                stats = conv.get("statistics", {})
                print(f"  - Sesión: {conv.get('session_id', 'Sin ID')[:12]}...")
                print(f"    Mensajes: {stats.get('message_count', 0)}")
                print(f"    Tokens: {stats.get('total_tokens', 0)}")
                print(f"    Costo: ${stats.get('estimated_total_cost', 0):.6f}")
                
        else:
            print("❌ No se pudo obtener la colección de conversaciones")
            
    except Exception as e:
        print(f"❌ Error trabajando con conversaciones: {e}")


def ejemplo_backend_integrado():
    """
    Ejemplo usando el backend integrado con ambas bases de datos.
    """
    print("\n=== Ejemplo Backend Integrado ===")
    
    try:
        # Obtener backend
        backend = get_chat_backend()
        
        if backend.is_ready():
            print("✅ Backend listo")
            
            # Obtener información de bases de datos
            db_info = backend.get_database_info()
            print(f"\n📊 Estado de conexiones:")
            print(f"  Conectado: {db_info.get('connected', False)}")
            print(f"  Cliente DB: {db_info.get('cliente_db', {}).get('name', 'N/A')}")
            print(f"  Chats DB: {db_info.get('chats_db', {}).get('name', 'N/A')}")
            
            # Ejemplo de query a base de clientes
            print("\n🔍 Query a base de clientes:")
            clientes = backend.query_cliente_database('clients', {"activo": True}, limit=3)
            print(f"  Clientes activos encontrados: {len(clientes)}")
            
            # Ejemplo de obtener datos de cliente específico
            if clientes:
                client_id = clientes[0].get("client_id")
                if client_id:
                    client_data = backend.get_client_data(client_id)
                    if client_data:
                        print(f"  Cliente detalle: {client_data.get('nombre', 'Sin nombre')}")
            
            # Simular envío de mensaje y guardado en chats
            print("\n💬 Simulando chat:")
            user_message = "¿Cuáles son tus servicios?"
            
            # Nota: Para probar completamente, necesitarías una API key válida
            print(f"  Mensaje simulado: {user_message}")
            print("  (Para prueba completa, configura OPENAI_API_KEY)")
            
        else:
            print("❌ Backend no está listo")
            
    except Exception as e:
        print(f"❌ Error en backend integrado: {e}")


def ejemplo_estadisticas_chats():
    """
    Ejemplo de análisis de estadísticas de chats.
    """
    print("\n=== Ejemplo Estadísticas de Chats ===")
    
    try:
        conversations_collection = get_chats_collection('conversations')
        
        if conversations_collection is not None:
            print("📊 Análisis de conversaciones:")
            
            # Estadísticas generales
            total_conversations = conversations_collection.count_documents({})
            print(f"  Total conversaciones: {total_conversations}")
            
            # Agregación para obtener estadísticas
            pipeline = [
                {
                    "$group": {
                        "_id": None,
                        "total_messages": {"$sum": "$statistics.message_count"},
                        "total_tokens": {"$sum": "$statistics.total_tokens"},
                        "total_cost": {"$sum": "$statistics.estimated_total_cost"},
                        "avg_messages_per_conversation": {"$avg": "$statistics.message_count"}
                    }
                }
            ]
            
            stats = list(conversations_collection.aggregate(pipeline))
            
            if stats:
                stat = stats[0]
                print(f"  Total mensajes: {stat.get('total_messages', 0)}")
                print(f"  Total tokens: {stat.get('total_tokens', 0)}")
                print(f"  Costo total: ${stat.get('total_cost', 0):.6f}")
                print(f"  Promedio mensajes/conversación: {stat.get('avg_messages_per_conversation', 0):.2f}")
            
            # Top modelos utilizados
            pipeline_models = [
                {"$group": {"_id": "$configuration.model", "count": {"$sum": 1}}},
                {"$sort": {"count": -1}},
                {"$limit": 5}
            ]
            
            top_models = list(conversations_collection.aggregate(pipeline_models))
            
            if top_models:
                print("\n🎯 Modelos más utilizados:")
                for model in top_models:
                    print(f"  - {model['_id']}: {model['count']} conversaciones")
            
        else:
            print("❌ No se pudo acceder a las conversaciones")
            
    except Exception as e:
        print(f"❌ Error en estadísticas: {e}")


if __name__ == "__main__":
    print("🚀 Iniciando ejemplos del sistema dual de bases de datos\n")
    
    try:
        # Ejecutar ejemplos
        ejemplo_dual_database()
        ejemplo_base_datos_clientes()
        ejemplo_base_datos_chats()
        ejemplo_backend_integrado()
        ejemplo_estadisticas_chats()
        
    except KeyboardInterrupt:
        print("\n⏹️ Ejecución interrumpida por el usuario")
    except Exception as e:
        logger.error(f"Error inesperado: {e}")
        print(f"\n❌ Error inesperado: {e}")
    finally:
        print("\n✅ Ejemplos del sistema dual completados")