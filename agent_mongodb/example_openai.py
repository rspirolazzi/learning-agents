"""
Ejemplos de uso de la conexión a OpenAI API (ChatGPT).
Este archivo demuestra cómo usar la clase OpenAIConnection en tu aplicación.
"""

from openai_connection import (
    OpenAIConnection, 
    get_openai_connection, 
    ask_chatgpt, 
    start_conversation, 
    continue_conversation
)
import logging
import json

# Configurar logging para el ejemplo
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def ejemplo_basico():
    """
    Ejemplo básico de uso de OpenAI API.
    """
    print("=== Ejemplo Básico de OpenAI ===")
    
    # Obtener la instancia singleton
    openai_conn = OpenAIConnection()
    
    # Verificar conexión
    if openai_conn.connect():
        print("✅ Conexión exitosa con OpenAI API")
        
        # Mostrar estadísticas de configuración
        stats = openai_conn.get_usage_stats()
        print(f"📊 Configuración actual:")
        print(f"  - Modelo: {stats['model']}")
        print(f"  - Max tokens: {stats['max_tokens']}")
        print(f"  - Temperature: {stats['temperature']}")
        print(f"  - Conectado: {stats['connected']}")
        
    else:
        print("❌ No se pudo conectar a OpenAI API")
        return


def ejemplo_pregunta_simple():
    """
    Ejemplo de pregunta simple usando la función de conveniencia.
    """
    print("\n=== Ejemplo Pregunta Simple ===")
    
    try:
        # Hacer una pregunta simple
        pregunta = "¿Cuál es la capital de Francia?"
        print(f"🤔 Pregunta: {pregunta}")
        
        respuesta = ask_chatgpt(pregunta)
        
        if respuesta:
            print(f"🤖 ChatGPT: {respuesta}")
        else:
            print("❌ No se obtuvo respuesta")
            
    except Exception as e:
        print(f"❌ Error: {e}")


def ejemplo_con_sistema():
    """
    Ejemplo usando un prompt de sistema.
    """
    print("\n=== Ejemplo con Prompt de Sistema ===")
    
    try:
        sistema = "Eres un experto en programación Python. Responde de manera técnica y precisa."
        pregunta = "¿Cuál es la diferencia entre una lista y una tupla en Python?"
        
        print(f"🎯 Sistema: {sistema}")
        print(f"🤔 Pregunta: {pregunta}")
        
        respuesta = ask_chatgpt(pregunta, sistema)
        
        if respuesta:
            print(f"🤖 ChatGPT: {respuesta}")
        else:
            print("❌ No se obtuvo respuesta")
            
    except Exception as e:
        print(f"❌ Error: {e}")


def ejemplo_conversacion():
    """
    Ejemplo de conversación con historial.
    """
    print("\n=== Ejemplo Conversación con Historial ===")
    
    try:
        # Iniciar conversación
        sistema = "Eres un asistente amigable que ayuda con programación."
        historial = start_conversation(sistema)
        
        # Primera pregunta
        pregunta1 = "¿Qué es Python?"
        print(f"👤 Usuario: {pregunta1}")
        
        respuesta1, historial = continue_conversation(pregunta1, historial, sistema)
        
        if respuesta1:
            print(f"🤖 ChatGPT: {respuesta1}")
        
        # Segunda pregunta (con contexto de la anterior)
        pregunta2 = "¿Cuáles son sus principales ventajas?"
        print(f"\n👤 Usuario: {pregunta2}")
        
        respuesta2, historial = continue_conversation(pregunta2, historial, sistema)
        
        if respuesta2:
            print(f"🤖 ChatGPT: {respuesta2}")
        
        print(f"\n📝 Historial tiene {len(historial)} mensajes")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def ejemplo_chat_avanzado():
    """
    Ejemplo usando métodos avanzados de la clase OpenAIConnection.
    """
    print("\n=== Ejemplo Chat Avanzado ===")
    
    try:
        openai_conn = get_openai_connection()
        
        # Preparar mensajes
        mensajes = [
            {"role": "system", "content": "Eres un analista de datos experto."},
            {"role": "user", "content": "Explica qué es MongoDB en 50 palabras."}
        ]
        
        print("🔄 Enviando mensajes a OpenAI...")
        
        # Llamada completa con detalles
        respuesta = openai_conn.chat_completion(
            messages=mensajes,
            temperature=0.5,
            max_tokens=100
        )
        
        if respuesta:
            print(f"✅ Respuesta recibida:")
            print(f"  - ID: {respuesta['id']}")
            print(f"  - Modelo: {respuesta['model']}")
            print(f"  - Tokens usados: {respuesta['usage']['total_tokens']}")
            print(f"  - Tokens de respuesta: {respuesta['usage']['completion_tokens']}")
            print(f"🤖 Contenido: {respuesta['choices'][0]['message']['content']}")
        else:
            print("❌ No se obtuvo respuesta")
            
    except Exception as e:
        print(f"❌ Error: {e}")


def ejemplo_contar_tokens():
    """
    Ejemplo de conteo de tokens.
    """
    print("\n=== Ejemplo Conteo de Tokens ===")
    
    try:
        openai_conn = get_openai_connection()
        
        textos = [
            "Hola, ¿cómo estás?",
            "Este es un texto más largo para probar el conteo de tokens en diferentes longitudes de texto.",
            "Python es un lenguaje de programación de alto nivel, interpretado y de propósito general."
        ]
        
        for i, texto in enumerate(textos, 1):
            tokens = openai_conn.count_tokens(texto)
            print(f"📝 Texto {i}: '{texto[:50]}{'...' if len(texto) > 50 else ''}'")
            print(f"🔢 Tokens: {tokens}")
            print()
            
    except Exception as e:
        print(f"❌ Error: {e}")


def ejemplo_modelos_disponibles():
    """
    Ejemplo para listar modelos disponibles.
    """
    print("\n=== Modelos Disponibles ===")
    
    try:
        openai_conn = get_openai_connection()
        modelos = openai_conn.get_available_models()
        
        if modelos:
            print(f"📋 {len(modelos)} modelos disponibles:")
            
            # Filtrar modelos de chat más comunes
            modelos_chat = [m for m in modelos if 'gpt' in m.lower()]
            
            print("🤖 Modelos de Chat (GPT):")
            for modelo in sorted(modelos_chat)[:10]:  # Mostrar solo los primeros 10
                print(f"  - {modelo}")
                
            if len(modelos_chat) > 10:
                print(f"  ... y {len(modelos_chat) - 10} más")
                
        else:
            print("❌ No se pudieron obtener los modelos")
            
    except Exception as e:
        print(f"❌ Error: {e}")


def ejemplo_embeddings():
    """
    Ejemplo de generación de embeddings.
    """
    print("\n=== Ejemplo Embeddings ===")
    
    try:
        openai_conn = get_openai_connection()
        
        texto = "Python es un excelente lenguaje de programación"
        print(f"📝 Texto: {texto}")
        
        embedding = openai_conn.generate_embedding(texto)
        
        if embedding:
            print(f"✅ Embedding generado:")
            print(f"  - Dimensiones: {len(embedding)}")
            print(f"  - Primeros 5 valores: {embedding[:5]}")
            print(f"  - Tipo: {type(embedding[0])}")
        else:
            print("❌ No se pudo generar el embedding")
            
    except Exception as e:
        print(f"❌ Error: {e}")


def ejemplo_singleton():
    """
    Ejemplo que demuestra el comportamiento singleton.
    """
    print("\n=== Ejemplo Singleton OpenAI ===")
    
    # Crear múltiples "instancias"
    conn1 = OpenAIConnection()
    conn2 = OpenAIConnection()
    conn3 = get_openai_connection()
    
    # Verificar que todas son la misma instancia
    print(f"conn1 es conn2: {conn1 is conn2}")
    print(f"conn1 es conn3: {conn1 is conn3}")
    print(f"ID de conn1: {id(conn1)}")
    print(f"ID de conn2: {id(conn2)}")
    print(f"ID de conn3: {id(conn3)}")
    
    print("🔗 Todas las instancias comparten la misma configuración")


if __name__ == "__main__":
    print("🚀 Iniciando ejemplos de OpenAI Connection\n")
    
    try:
        # Ejecutar ejemplos
        ejemplo_basico()
        ejemplo_pregunta_simple()
        ejemplo_con_sistema()
        ejemplo_conversacion()
        ejemplo_chat_avanzado()
        ejemplo_contar_tokens()
        ejemplo_modelos_disponibles()
        ejemplo_embeddings()
        ejemplo_singleton()
        
    except KeyboardInterrupt:
        print("\n⏹️ Ejecución interrumpida por el usuario")
    except Exception as e:
        logger.error(f"Error inesperado: {e}")
        print(f"\n❌ Error inesperado: {e}")
    finally:
        print("\n✅ Ejemplos de OpenAI completados")