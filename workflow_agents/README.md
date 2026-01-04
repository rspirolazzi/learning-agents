# 🤖 Sistema de Gestión de Agentes IA

Un framework modular para crear y gestionar agentes de inteligencia artificial con conexión a OpenAI.

## 📁 Estructura del Proyecto

```
workflow_agents/
├── .env                    # Variables de entorno (configuración)
├── requirements.txt        # Dependencias de Python
├── client_openia.py       # Conexión a OpenAI
├── main.py                # Archivo principal de demostración
├── calendar_workflow_demo.py # Demo de workflows de calendario
├── 1-prompt-chaining.py   # Ejemplo de encadenamiento de prompts
├── agents/                # Módulo de agentes IA
│   ├── __init__.py
│   ├── base_agent.py      # Clase base para agentes
│   └── calendar_agents.py # Agentes especializados en calendario
├── tools/                 # Módulo de herramientas
│   ├── __init__.py
│   └── base_tool.py       # Clase base para herramientas
├── connectors/            # Módulo de conectores
│   ├── __init__.py
│   └── base_connector.py  # Clase base para conectores
└── workflows/             # Módulo de workflows ⭐ NUEVO
    ├── __init__.py
    ├── base_workflow.py   # Sistema base de workflows
    └── simple_workflow.py # Workflows simplificados
```

## 🚀 Configuración Inicial

### 1. Configurar Variables de Entorno

Edita el archivo `.env` con tu configuración de OpenAI:

```env
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_API_KEY=tu_api_key_aqui
OPENAI_MODEL=gpt-4-turbo-preview
MAX_TOKENS=4000
TEMPERATURE=0.7
```

### 2. Instalar Dependencias

```bash
pip install -r requirements.txt
```

### 3. Probar la Configuración

```bash
python main.py
```

## 📚 Componentes Principales

### 🔌 Client OpenAI (`client_openia.py`)

Maneja la conexión con la API de OpenAI:

```python
from client_openia import client, model, openai_connection

# Usar el cliente directamente
response = client.chat.completions.create(
    model=model,
    messages=[{"role": "user", "content": "Hola"}]
)

# Probar conexión
if openai_connection.test_connection():
    print("Conexión exitosa")
```

### 🤖 Agentes (`agents/`)

Clases para crear agentes IA especializados:

```python
from agents.base_agent import BaseAgent, AgentResponse

class MiAgente(BaseAgent):
    async def process(self, input_data: str, context = None) -> AgentResponse:
        # Tu lógica aquí
        return AgentResponse(content="Respuesta", success=True)
```

### 🛠️ Herramientas (`tools/`)

Funcionalidades que pueden usar los agentes:

```python
from tools.base_tool import BaseTool, ToolResult, ToolParameter

class MiHerramienta(BaseTool):
    def _define_parameters(self):
        return [ToolParameter(name="param", type="string", required=True)]
    
    async def execute(self, **kwargs) -> ToolResult:
        # Tu lógica aquí
        return ToolResult(success=True, data="resultado")
```

### 🔗 Conectores (`connectors/`)

Interfaces para comunicación externa:

```python
from connectors.base_connector import BaseConnector, ConnectorConfig

class MiConector(BaseConnector):
    async def connect(self) -> bool:
        # Lógica de conexión
        return True
    
    async def send_message(self, message) -> bool:
        # Lógica de envío
        return True
```

### 🔄 Workflows (`workflows/`) ⭐ NUEVO

Sistema para encadenar agentes con lógica condicional:

```python
from workflows.simple_workflow import SimpleWorkflow

# Crear workflow condicional
workflow = SimpleWorkflow("mi_workflow", "Descripción")

# Configurar ramificación condicional
workflow.create_conditional_branch_workflow(
    validator_config={
        'name': 'validador',
        'agent': mi_agente_validador,
        'condition': {
            'field': 'last_response.metadata.is_valid',
            'operator': 'eq',
            'value': True
        }
    },
    processor_config={
        'name': 'procesador',
        'agent': mi_agente_procesador
    }
)

# Ejecutar workflow
execution = await workflow.execute("input del usuario")
```

## 💡 Ejemplos de Uso

### Crear un Workflow de Calendario (Tu Caso de Uso)

```python
import asyncio
from workflows.simple_workflow import SimpleWorkflow
from agents.calendar_agents import CalendarValidatorAgent, CalendarExtractorAgent, CalendarResponseAgent

async def main():
    # Crear agentes
    validator = CalendarValidatorAgent()
    extractor = CalendarExtractorAgent() 
    responder = CalendarResponseAgent()
    
    # Crear workflow
    workflow = SimpleWorkflow("calendar_processing")
    
    # Configurar: Si agente 1 es true → continuar con agente 2, sino → finalizar
    workflow.create_conditional_branch_workflow(
        validator_config={
            'name': 'validator',
            'agent': validator,
            'condition': {
                'field': 'last_response.metadata.is_calendar_event',
                'operator': 'eq', 
                'value': True
            }
        },
        processor_config={
            'name': 'extractor',
            'agent': extractor
        },
        failure_step_config={
            'name': 'responder', 
            'agent': responder
        }
    )
    
    # Ejecutar con diferentes inputs
    inputs = [
        "Hola, ¿cómo estás?",  # → No es calendario → responder
        "Reunión mañana 3pm con equipo"  # → Es calendario → extraer
    ]
    
    for input_msg in inputs:
        execution = await workflow.execute(input_msg)
        print(f"Input: {input_msg}")
        print(f"Resultado: {execution.final_output}")

asyncio.run(main())
```

### Ejecutar Demo Completa

```bash
# Demo de workflows de calendario
python calendar_workflow_demo.py
```

### Crear un Agente Simple

```python
import asyncio
from agents.base_agent import BaseAgent, AgentResponse
from client_openia import client, model

class AsistentePersonal(BaseAgent):
    async def process(self, input_data: str, context = None) -> AgentResponse:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "Eres un asistente personal útil."},
                {"role": "user", "content": input_data}
            ]
        )
        
        return AgentResponse(
            content=response.choices[0].message.content,
            success=True
        )

# Usar el agente
async def main():
    agente = AsistentePersonal("Asistente", "Mi asistente personal")
    respuesta = await agente.process("¿Qué tiempo hace hoy?")
    print(respuesta.content)

asyncio.run(main())
```

### Crear una Herramienta

```python
from tools.base_tool import BaseTool, ToolParameter, ToolResult

class BuscadorWeb(BaseTool):
    def _define_parameters(self):
        return [
            ToolParameter(name="query", type="string", description="Término de búsqueda", required=True)
        ]
    
    async def execute(self, **kwargs) -> ToolResult:
        query = kwargs["query"]
        # Aquí iría la lógica de búsqueda web
        resultados = f"Resultados para: {query}"
        
        return ToolResult(
            success=True,
            data=resultados,
            metadata={"query": query}
        )
```

## 🔧 Características

- ✅ **Modular**: Componentes independientes y reutilizables
- ✅ **Asíncrono**: Soporte completo para operaciones async/await
- ✅ **Tipado**: Usa Pydantic para validación de datos
- ✅ **Configurable**: Variables de entorno para configuración
- ✅ **Extensible**: Fácil de extender con nuevos agentes, herramientas y conectores
- ✅ **Historial**: Seguimiento automático de interacciones
- ✅ **Manejo de Errores**: Gestión robusta de errores
- ✅ **Workflows**: Sistema de encadenamiento de agentes con lógica condicional ⭐
- ✅ **Validación**: Condiciones flexibles para controlar el flujo de ejecución
- ✅ **Mapeo de Datos**: Sistema para transformar datos entre pasos

## 📝 Próximos Pasos

1. **Implementar Agentes Específicos**: Crear agentes para tareas específicas
2. **Agregar Más Herramientas**: Desarrollar herramientas para APIs externas
3. **Conectores Avanzados**: Implementar conectores para bases de datos, MQTT, etc.
4. **Sistema de Workflows**: Crear flujos de trabajo entre agentes
5. **Interfaz Web**: Desarrollar una interfaz web para gestionar agentes

## 🤝 Contribuir

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT - ver el archivo [LICENSE](LICENSE) para detalles.