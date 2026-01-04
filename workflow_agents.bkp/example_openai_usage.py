"""
Ejemplo de uso del módulo OpenAI/DeepSeek

Este archivo muestra cómo usar el cliente OpenAI/DeepSeek
en diferentes escenarios de uso.
"""

from openai_client import (
    get_openai_client,
    chat_completion,
    simple_chat,
    openai_connection,
    ProviderConfigs
)
import logging
import asyncio
from typing import List, Dict

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AIAssistant:
    """
    Ejemplo de asistente de IA que utiliza OpenAI/DeepSeek
    """
    
    def __init__(self, system_message: str = None):
        self.system_message = system_message or "Eres un asistente de IA útil y preciso."
        self.conversation_history: List[Dict[str, str]] = []
    
    def add_system_message(self):
        """Agrega el mensaje del sistema al historial si no existe"""
        if not self.conversation_history or self.conversation_history[0]["role"] != "system":
            self.conversation_history.insert(0, {
                "role": "system", 
                "content": self.system_message
            })
    
    def chat(self, user_message: str, model: str = None) -> str:
        """
        Realiza un chat manteniendo el historial de conversación
        
        Args:
            user_message: Mensaje del usuario
            model: Modelo a usar (opcional)
            
        Returns:
            str: Respuesta del asistente
        """
        try:
            # Agregar mensaje del sistema si es la primera interacción
            self.add_system_message()
            
            # Agregar mensaje del usuario
            self.conversation_history.append({
                "role": "user",
                "content": user_message
            })
            
            # Obtener respuesta
            response = chat_completion(
                messages=self.conversation_history,
                model=model,
                temperature=0.7
            )
            
            assistant_message = response.choices[0].message.content
            
            # Agregar respuesta al historial
            self.conversation_history.append({
                "role": "assistant",
                "content": assistant_message
            })
            
            logger.info(f"Chat completado. Tokens usados: {response.usage.total_tokens if response.usage else 'N/A'}")
            
            return assistant_message
            
        except Exception as e:
            logger.error(f"Error en chat: {e}")
            raise
    
    def clear_history(self):
        """Limpia el historial de conversación"""
        self.conversation_history = []
        logger.info("Historial de conversación limpiado")
    
    def get_conversation_summary(self) -> str:
        """
        Obtiene un resumen de la conversación
        
        Returns:
            str: Resumen de la conversación
        """
        if len(self.conversation_history) <= 1:  # Solo sistema o vacío
            return "No hay conversación para resumir"
        
        # Crear prompt para resumen
        messages_text = "\n".join([
            f"{msg['role']}: {msg['content']}" 
            for msg in self.conversation_history[1:]  # Excluir mensaje del sistema
        ])
        
        summary_prompt = f"""
        Por favor, proporciona un resumen conciso de la siguiente conversación:

        {messages_text}

        Resumen:
        """
        
        return simple_chat(
            prompt=summary_prompt,
            system_message="Eres un experto en resumir conversaciones de manera clara y concisa."
        )


class CodeAssistant(AIAssistant):
    """
    Asistente especializado en programación
    """
    
    def __init__(self):
        super().__init__(
            "Eres un experto programador con amplio conocimiento en múltiples lenguajes. "
            "Proporciona código limpio, bien documentado y siguiendo las mejores prácticas."
        )
    
    def review_code(self, code: str, language: str = "python") -> str:
        """
        Revisa código y proporciona sugerencias
        
        Args:
            code: Código a revisar
            language: Lenguaje de programación
            
        Returns:
            str: Revisión y sugerencias
        """
        prompt = f"""
        Por favor, revisa el siguiente código en {language} y proporciona:
        1. Análisis de calidad del código
        2. Sugerencias de mejora
        3. Posibles bugs o problemas
        4. Recomendaciones de optimización

        Código:
        ```{language}
        {code}
        ```
        """
        
        return self.chat(prompt)
    
    def generate_tests(self, code: str, language: str = "python") -> str:
        """
        Genera tests para el código proporcionado
        
        Args:
            code: Código para el que generar tests
            language: Lenguaje de programación
            
        Returns:
            str: Tests generados
        """
        prompt = f"""
        Genera tests unitarios comprehensivos para el siguiente código en {language}.
        Incluye casos de prueba para:
        - Funcionamiento normal
        - Casos edge
        - Manejo de errores

        Código:
        ```{language}
        {code}
        ```
        
        Proporciona los tests en el formato apropiado para {language}.
        """
        
        return self.chat(prompt)


def example_simple_usage():
    """
    Ejemplo de uso simple del cliente
    """
    print("=== Ejemplo de uso simple ===")
    
    try:
        # Verificar conexión
        health = openai_connection.health_check()
        print(f"Estado de salud: {health}")
        
        if not health['connected']:
            print("❌ No hay conexión con la API")
            return
        
        # Chat simple
        response = simple_chat(
            prompt="Explícame qué es el patrón singleton en programación",
            system_message="Eres un profesor de programación experto"
        )
        
        print(f"Respuesta: {response[:200]}...")
        
    except Exception as e:
        print(f"Error en ejemplo simple: {e}")


def example_conversation():
    """
    Ejemplo de conversación con historial
    """
    print("\n=== Ejemplo de conversación ===")
    
    try:
        assistant = AIAssistant("Eres un experto en Python y desarrollo de software.")
        
        # Primera pregunta
        response1 = assistant.chat("¿Qué es MongoDB y para qué se usa?")
        print(f"Asistente: {response1[:200]}...")
        
        # Pregunta de seguimiento
        response2 = assistant.chat("¿Cómo se compara con PostgreSQL?")
        print(f"Asistente: {response2[:200]}...")
        
        # Resumen de la conversación
        summary = assistant.get_conversation_summary()
        print(f"Resumen: {summary[:200]}...")
        
    except Exception as e:
        print(f"Error en ejemplo de conversación: {e}")


def example_code_assistant():
    """
    Ejemplo del asistente de código
    """
    print("\n=== Ejemplo de asistente de código ===")
    
    try:
        code_assistant = CodeAssistant()
        
        # Código de ejemplo para revisar
        sample_code = """
def calculate_average(numbers):
    total = 0
    for num in numbers:
        total += num
    return total / len(numbers)
"""
        
        # Revisar código
        review = code_assistant.review_code(sample_code, "python")
        print(f"Revisión de código: {review[:300]}...")
        
        # Generar tests
        tests = code_assistant.generate_tests(sample_code, "python")
        print(f"Tests generados: {tests[:300]}...")
        
    except Exception as e:
        print(f"Error en ejemplo de asistente de código: {e}")


def example_streaming():
    """
    Ejemplo de streaming de respuesta
    """
    print("\n=== Ejemplo de streaming ===")
    
    try:
        client = get_openai_client()
        
        messages = [
            {"role": "system", "content": "Eres un escritor creativo."},
            {"role": "user", "content": "Escribe un párrafo sobre la importancia de la tecnología en la educación."}
        ]
        
        print("Respuesta en streaming:")
        stream = client.chat.completions.create(
            model=None,  # Usará el modelo por defecto
            messages=messages,
            stream=True,
            temperature=0.8
        )
        
        for chunk in stream:
            if chunk.choices[0].delta.content is not None:
                print(chunk.choices[0].delta.content, end="", flush=True)
        
        print("\n")
        
    except Exception as e:
        print(f"Error en ejemplo de streaming: {e}")


def example_model_info():
    """
    Ejemplo para obtener información de modelos
    """
    print("\n=== Información de modelos ===")
    
    try:
        # Obtener modelos disponibles
        models = openai_connection.get_available_models()
        print(f"Modelos disponibles: {len(models)}")
        
        if models:
            print("Primeros 5 modelos:", models[:5])
        
        # Configuraciones de proveedores
        print("\nConfiguraciones de proveedores:")
        print(f"OpenAI: {ProviderConfigs.OPENAI}")
        print(f"DeepSeek: {ProviderConfigs.DEEPSEEK}")
        print(f"Ollama Local: {ProviderConfigs.LOCAL_OLLAMA}")
        
    except Exception as e:
        print(f"Error obteniendo información de modelos: {e}")


def example_error_handling():
    """
    Ejemplo de manejo de errores
    """
    print("\n=== Ejemplo de manejo de errores ===")
    
    try:
        # Intentar con un modelo que no existe
        response = simple_chat(
            prompt="Hola",
            model="modelo-que-no-existe"
        )
        print(f"Respuesta: {response}")
        
    except Exception as e:
        print(f"Error capturado correctamente: {type(e).__name__}: {e}")
        
        # Intentar con modelo por defecto
        try:
            response = simple_chat(prompt="Hola, ¿cómo estás?")
            print(f"Respuesta con modelo por defecto: {response[:100]}...")
        except Exception as e2:
            print(f"Error persistente: {e2}")


if __name__ == "__main__":
    print("🤖 Iniciando ejemplos de OpenAI/DeepSeek Client\n")
    
    # Ejecutar ejemplos
    example_simple_usage()
    example_conversation()
    example_code_assistant()
    example_streaming()
    example_model_info()
    example_error_handling()
    
    print("\n✅ Ejemplos completados")
    
    # Cerrar conexión al finalizar
    openai_connection.close_connection()
    print("🔒 Conexión cerrada")