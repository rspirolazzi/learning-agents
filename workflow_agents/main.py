"""
Archivo principal para demostrar el uso del sistema de agentes IA
"""

import asyncio
import os
from client_openia import openai_connection, client, model
from agents.base_agent import BaseAgent, AgentResponse
from tools.base_tool import BaseTool, ToolParameter, ToolResult
from connectors.base_connector import BaseConnector, ConnectorConfig, ConnectorMessage
from typing import Dict, Any, List

class ExampleAgent(BaseAgent):
    """Agente de ejemplo que usa OpenAI"""
    
    async def process(self, input_data: str, context: Dict[str, Any] = None) -> AgentResponse:
        try:
            # Usar el cliente de OpenAI configurado
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": "Eres un asistente útil."},
                    {"role": "user", "content": input_data}
                ],
                max_tokens=openai_connection.max_tokens,
                temperature=openai_connection.temperature
            )
            
            content = response.choices[0].message.content
            agent_response = AgentResponse(
                content=content,
                success=True,
                metadata={
                    "model_used": model,
                    "tokens_used": response.usage.total_tokens if response.usage else 0
                }
            )
            
            # Agregar al historial
            self.add_to_history(input_data, agent_response, context)
            
            return agent_response
            
        except Exception as e:
            error_response = AgentResponse(
                content="",
                success=False,
                error_message=str(e)
            )
            self.add_to_history(input_data, error_response, context)
            return error_response

class ExampleTool(BaseTool):
    """Herramienta de ejemplo para calcular"""
    
    def _define_parameters(self) -> List[ToolParameter]:
        return [
            ToolParameter(
                name="operation",
                type="string",
                description="Operación a realizar (add, subtract, multiply, divide)",
                required=True
            ),
            ToolParameter(
                name="a",
                type="number",
                description="Primer número",
                required=True
            ),
            ToolParameter(
                name="b",
                type="number",
                description="Segundo número",
                required=True
            )
        ]
    
    async def execute(self, **kwargs) -> ToolResult:
        try:
            self.validate_parameters(**kwargs)
            
            operation = kwargs["operation"]
            a = float(kwargs["a"])
            b = float(kwargs["b"])
            
            if operation == "add":
                result = a + b
            elif operation == "subtract":
                result = a - b
            elif operation == "multiply":
                result = a * b
            elif operation == "divide":
                if b == 0:
                    raise ValueError("División por cero no permitida")
                result = a / b
            else:
                raise ValueError(f"Operación no soportada: {operation}")
            
            return ToolResult(
                success=True,
                data=result,
                metadata={"operation": operation, "operands": [a, b]}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error_message=str(e)
            )

async def main():
    """Función principal de demostración"""
    print("🤖 Sistema de Gestión de Agentes IA")
    print("=" * 50)
    
    # Probar conexión a OpenAI
    print("\n1. Probando conexión a OpenAI...")
    if openai_connection.test_connection():
        print("✅ Conexión exitosa")
        print(f"   Modelo: {openai_connection.model}")
        print(f"   Max tokens: {openai_connection.max_tokens}")
        print(f"   Temperature: {openai_connection.temperature}")
    else:
        print("❌ Error en la conexión")
        print("   Verifica tu API key en el archivo .env")
        return
    
    # Crear y probar agente
    print("\n2. Creando agente de ejemplo...")
    agent = ExampleAgent(
        name="AsistenteGeneral",
        description="Agente de propósito general usando OpenAI"
    )
    
    print("   Enviando mensaje al agente...")
    response = await agent.process("Hola, ¿puedes explicarme qué eres?")
    
    if response.success:
        print("✅ Respuesta del agente:")
        print(f"   {response.content}")
        print(f"   Tokens usados: {response.metadata.get('tokens_used', 'N/A')}")
    else:
        print(f"❌ Error: {response.error_message}")
    
    # Crear y probar herramienta
    print("\n3. Creando herramienta de ejemplo...")
    tool = ExampleTool(
        name="Calculadora",
        description="Herramienta para operaciones matemáticas básicas"
    )
    
    print("   Ejecutando operación: 15 + 27...")
    tool_result = await tool.execute(operation="add", a=15, b=27)
    
    if tool_result.success:
        print(f"✅ Resultado: {tool_result.data}")
    else:
        print(f"❌ Error: {tool_result.error_message}")
    
    # Mostrar historial del agente
    print("\n4. Historial del agente:")
    history = agent.get_history()
    for i, entry in enumerate(history, 1):
        print(f"   Interacción {i}:")
        print(f"     Input: {entry['input'][:50]}...")
        print(f"     Success: {entry['response']['success']}")
        print(f"     Timestamp: {entry['timestamp']}")
    
    print("\n🎉 Demostración completada")
    
    # Preguntar si quiere ver demo de workflows
    print("\n" + "=" * 50)
    print("💡 ¿Quieres ver una demostración de workflows de calendario?")
    print("   Ejecuta: python calendar_workflow_demo.py")
    print("=" * 50)

if __name__ == "__main__":
    asyncio.run(main())