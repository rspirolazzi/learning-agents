"""
Ejemplos de uso del Agente Inteligente (MongoDB + OpenAI).
Demuestra cómo usar la integración completa para crear un asistente inteligente.
"""

from intelligent_agent import IntelligentAgent, create_agent, quick_chat
import logging
import time

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def ejemplo_chat_basico():
    """
    Ejemplo básico de chat con el agente inteligente.
    """
    print("=== Ejemplo Chat Básico con Agente Inteligente ===")
    
    try:
        # Crear agente
        agent = create_agent("MiAsistente")
        
        # Simular conversación con un usuario
        user_id = "usuario_123"
        
        mensajes = [
            "Hola, ¿puedes ayudarme con Python?",
            "¿Qué es una función lambda?",
            "¿Puedes darme un ejemplo práctico?"
        ]
        
        for i, mensaje in enumerate(mensajes, 1):
            print(f"\n👤 Usuario: {mensaje}")
            
            result = agent.intelligent_chat(user_id, mensaje)
            
            if result["success"]:
                print(f"🤖 Agente: {result['response']}")
                print(f"📝 Conversación ID: {result['conversation_id']}")
                
                if result["knowledge_used"]:
                    print(f"📚 Conocimiento utilizado: {len(result['knowledge_used'])} elementos")
            else:
                print(f"❌ Error: {result.get('error', 'Error desconocido')}")
            
            # Pausa pequeña entre mensajes
            time.sleep(1)
            
    except Exception as e:
        print(f"❌ Error en chat básico: {e}")


def ejemplo_base_conocimiento():
    """
    Ejemplo de manejo de base de conocimiento.
    """
    print("\n=== Ejemplo Base de Conocimiento ===")
    
    try:
        agent = create_agent("ExpertoMongoDB")
        
        # Agregar conocimiento a la base
        conocimientos = [
            {
                "topic": "MongoDB",
                "content": "MongoDB es una base de datos NoSQL orientada a documentos que almacena datos en formato BSON (Binary JSON)."
            },
            {
                "topic": "Python",
                "content": "Python es un lenguaje de programación de alto nivel, interpretado y de propósito general con sintaxis simple y legible."
            },
            {
                "topic": "OpenAI",
                "content": "OpenAI es una empresa de investigación en inteligencia artificial que desarrolla modelos de lenguaje como GPT."
            }
        ]
        
        print("📚 Agregando conocimiento a la base...")
        for conocimiento in conocimientos:
            knowledge_id = agent.save_knowledge(
                topic=conocimiento["topic"],
                content=conocimiento["content"],
                source="ejemplo_manual"
            )
            print(f"✅ {conocimiento['topic']}: {knowledge_id}")
        
        # Probar búsqueda de conocimiento
        print("\n🔍 Buscando conocimiento...")
        queries = ["MongoDB", "base de datos", "programación"]
        
        for query in queries:
            results = agent.search_knowledge(query)
            print(f"\n📝 Búsqueda: '{query}' - {len(results)} resultados:")
            
            for result in results:
                print(f"  - {result['topic']}: {result['content'][:100]}...")
        
        # Chat usando el conocimiento
        print("\n💬 Chat con conocimiento:")
        user_id = "usuario_experto"
        
        preguntas = [
            "¿Qué es MongoDB?",
            "¿Cómo se relaciona Python con bases de datos?",
            "¿Qué ventajas tiene usar OpenAI?"
        ]
        
        for pregunta in preguntas:
            print(f"\n👤 Usuario: {pregunta}")
            
            result = agent.intelligent_chat(user_id, pregunta, use_knowledge=True)
            
            if result["success"]:
                print(f"🤖 Agente: {result['response']}")
                
                if result["knowledge_used"]:
                    print(f"📚 Usó {len(result['knowledge_used'])} elementos de conocimiento")
            
    except Exception as e:
        print(f"❌ Error en base de conocimiento: {e}")


def ejemplo_historial_conversaciones():
    """
    Ejemplo de manejo de historial de conversaciones.
    """
    print("\n=== Ejemplo Historial de Conversaciones ===")
    
    try:
        agent = create_agent("AsistenteMemoria")
        user_id = "usuario_historial"
        
        # Serie de conversaciones relacionadas
        conversaciones = [
            "Me gusta la programación",
            "¿Cuál lenguaje me recomiendas para empezar?",
            "¿Python es bueno para machine learning?",
            "¿Qué librerías de Python me recomiendas?",
            "¿Recuerdas qué lenguaje me recomendaste?"
        ]
        
        print("🔄 Iniciando conversación con memoria...")
        
        for i, mensaje in enumerate(conversaciones, 1):
            print(f"\n💬 Mensaje {i}")
            print(f"👤 Usuario: {mensaje}")
            
            result = agent.intelligent_chat(user_id, mensaje)
            
            if result["success"]:
                print(f"🤖 Agente: {result['response']}")
            
            time.sleep(1)
        
        # Mostrar historial de conversaciones del usuario
        print(f"\n📜 Historial de conversaciones para {user_id}:")
        conversaciones_guardadas = agent.get_user_conversations(user_id)
        
        for i, conv in enumerate(conversaciones_guardadas, 1):
            print(f"\n🗂️ Conversación {i} (ID: {conv['_id']}):")
            print(f"   📅 Fecha: {conv['created_at']}")
            print(f"   💬 Mensajes: {len(conv['messages'])}")
            
            # Mostrar últimos 2 mensajes
            for msg in conv['messages'][-2:]:
                print(f"   {msg['role']}: {msg['content'][:100]}...")
        
    except Exception as e:
        print(f"❌ Error en historial: {e}")


def ejemplo_aprendizaje_automatico():
    """
    Ejemplo de aprendizaje automático a partir de conversaciones.
    """
    print("\n=== Ejemplo Aprendizaje Automático ===")
    
    try:
        agent = create_agent("AgenteAprendiz")
        user_id = "usuario_maestro"
        
        # Conversación educativa
        intercambios = [
            ("¿Qué es un patrón Singleton?", None),
            ("El patrón Singleton garantiza que una clase tenga solo una instancia", None),
            ("¿Cuáles son sus ventajas?", None),
            ("Las ventajas incluyen control de acceso a recursos, reducción de memoria y punto de acceso global", None)
        ]
        
        print("🎓 Simulando conversación educativa...")
        conversation_id = None
        
        for pregunta, respuesta in intercambios:
            print(f"\n👤 Usuario: {pregunta}")
            
            result = agent.intelligent_chat(user_id, pregunta)
            
            if result["success"]:
                print(f"🤖 Agente: {result['response']}")
                conversation_id = result["conversation_id"]
            
            if respuesta:
                print(f"👤 Usuario: {respuesta}")
                result = agent.intelligent_chat(user_id, respuesta)
        
        # Intentar extraer conocimiento de la conversación
        if conversation_id:
            print(f"\n🧠 Extrayendo conocimiento de la conversación {conversation_id}...")
            
            success = agent.learn_from_conversation(conversation_id)
            
            if success:
                print("✅ Conocimiento extraído exitosamente")
                
                # Verificar que el conocimiento fue guardado
                knowledge_items = agent.search_knowledge("Singleton")
                print(f"📚 Elementos de conocimiento sobre 'Singleton': {len(knowledge_items)}")
                
                for item in knowledge_items:
                    if item.get('source') == 'conversation_analysis':
                        print(f"   - {item['topic']}: {item['content'][:100]}...")
            else:
                print("❌ No se pudo extraer conocimiento")
        
    except Exception as e:
        print(f"❌ Error en aprendizaje: {e}")


def ejemplo_estadisticas():
    """
    Ejemplo de obtención de estadísticas del agente.
    """
    print("\n=== Ejemplo Estadísticas del Agente ===")
    
    try:
        agent = create_agent("AgenteStats")
        
        # Obtener estadísticas
        stats = agent.get_stats()
        
        if stats:
            print("📊 Estadísticas del Agente:")
            print(f"  - Nombre: {stats.get('agent_name', 'N/A')}")
            print(f"  - Total de conversaciones: {stats.get('total_conversations', 0)}")
            print(f"  - Total de elementos de conocimiento: {stats.get('total_knowledge_items', 0)}")
            
            top_users = stats.get('top_users', [])
            if top_users:
                print(f"  - Top usuarios:")
                for user in top_users:
                    print(f"    • {user['_id']}: {user['count']} conversaciones")
            else:
                print("  - No hay usuarios activos aún")
        else:
            print("❌ No se pudieron obtener estadísticas")
        
    except Exception as e:
        print(f"❌ Error obteniendo estadísticas: {e}")


def ejemplo_chat_rapido():
    """
    Ejemplo usando la función de chat rápido.
    """
    print("\n=== Ejemplo Chat Rápido ===")
    
    try:
        user_id = "usuario_rapido"
        
        preguntas = [
            "¿Cuál es la capital de España?",
            "¿Cómo se dice 'hola' en inglés?",
            "¿Qué es la inteligencia artificial?"
        ]
        
        for pregunta in preguntas:
            print(f"\n👤 Usuario: {pregunta}")
            
            respuesta = quick_chat(user_id, pregunta, "ChatRapido")
            print(f"🤖 Agente: {respuesta}")
        
    except Exception as e:
        print(f"❌ Error en chat rápido: {e}")


if __name__ == "__main__":
    print("🚀 Iniciando ejemplos del Agente Inteligente\n")
    
    try:
        # Ejecutar ejemplos
        ejemplo_chat_basico()
        ejemplo_base_conocimiento()
        ejemplo_historial_conversaciones()
        ejemplo_aprendizaje_automatico()
        ejemplo_estadisticas()
        ejemplo_chat_rapido()
        
    except KeyboardInterrupt:
        print("\n⏹️ Ejecución interrumpida por el usuario")
    except Exception as e:
        logger.error(f"Error inesperado: {e}")
        print(f"\n❌ Error inesperado: {e}")
    finally:
        print("\n✅ Ejemplos del Agente Inteligente completados")