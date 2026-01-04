# Sistema de Gestión de Workflows de Agentes (Agent Orchestrator)

Un sistema modular y extensible para orquestar workflows de agentes de procesamiento de datos, diseñado para ser altamente configurable y fácil de expandir.

## 🏗️ Arquitectura del Sistema

### Componentes Principales

1. **BaseConnector**: Clase abstracta para conectores de datos
2. **BaseAgent**: Clase abstracta para agentes de procesamiento
3. **WorkflowOrchestrator**: Motor de orquestación principal
4. **Configuración JSON**: Define la secuencia de ejecución

## 📁 Estructura del Proyecto

```
agents_manager/
├── main.py                     # Archivo principal de demostración
├── orchestrator.py             # Motor de orquestación
├── workflow_config.json        # Configuración del workflow
├── core/
│   ├── __init__.py
│   └── base_classes.py         # Clases abstractas base
├── connectors/
│   ├── __init__.py
│   └── sql_connector.py        # Conector SQL de ejemplo
└── agents/
    ├── __init__.py
    ├── data_extractor_agent.py  # Agente extractor de datos
    └── data_transformer_agent.py # Agente transformador de datos
```

## 🚀 Inicio Rápido

### Prerrequisitos

- Python 3.7+
- Bibliotecas estándar de Python (no requiere instalaciones adicionales)

### Ejecutar el Sistema

1. **Modo Automático** (demostración completa):
```bash
python main.py
# Seleccionar opción 1
```

2. **Modo Interactivo** (exploración manual):
```bash
python main.py
# Seleccionar opción 2
```

## 🔧 Configuración del Workflow

El archivo `workflow_config.json` define la secuencia de ejecución:

```json
{
  "name": "User Data Processing Workflow",
  "description": "Workflow que extrae información de usuario y genera un reporte formateado",
  "workflow": [
    {
      "step": 1,
      "agent": "DataExtractor",
      "task": "get_user_info",
      "description": "Extrae información detallada de un usuario específico"
    },
    {
      "step": 2,
      "agent": "DataTransformer", 
      "task": "format_report",
      "description": "Transforma los datos extraídos en un reporte estructurado"
    }
  ]
}
```

## 🤖 Agentes Disponibles

### DataExtractorAgent

Especializado en extraer datos de múltiples fuentes:

- **get_user_info**: Extrae información de un usuario específico
- **get_orders_by_user**: Obtiene órdenes de un usuario
- **extract_all_users**: Extrae todos los usuarios
- **extract_summary**: Genera resumen de datos

### DataTransformerAgent

Especializado en transformar y formatear datos:

- **format_report**: Genera reportes estructurados
- **format_user_summary**: Crea resúmenes concisos
- **json_to_csv**: Convierte JSON a formato CSV
- **normalize_data**: Normaliza estructura de datos
- **aggregate_data**: Agrega y resume datos múltiples

## 🔌 Conectores

### SQLConnector

Simula conexiones a bases de datos SQL:

- Conexión simulada con datos de prueba
- Soporte para consultas SELECT, INSERT, UPDATE, DELETE
- Manejo de parámetros y transacciones simuladas

## 🎯 Ejemplos de Uso

### Ejemplo 1: Extracción Básica de Usuario

```python
from orchestrator import WorkflowOrchestrator
from connectors import SQLConnector
from agents import DataExtractorAgent, DataTransformerAgent

# Crear orquestador
orchestrator = WorkflowOrchestrator("workflow_config.json")

# Configurar conector
sql_connector = SQLConnector({
    'host': 'localhost',
    'port': 5432,
    'database': 'example_db'
})
sql_connector.connect()

# Crear y registrar agentes
extractor = DataExtractorAgent("DataExtractor")
extractor.add_connector('sql', sql_connector)

transformer = DataTransformerAgent("DataTransformer")

orchestrator.register_agent(extractor)
orchestrator.register_agent(transformer)

# Ejecutar workflow
result = orchestrator.run_workflow({'user_id': 1})
print(result)
```

### Ejemplo 2: Workflow Personalizado

```python
# Modificar tareas dinámicamente
orchestrator.workflow_steps[0].task = "extract_summary"
orchestrator.workflow_steps[1].task = "aggregate_data"

# Ejecutar con nueva configuración
result = orchestrator.run_workflow({})
```

## 🧩 Extensibilidad

### Crear un Nuevo Conector

```python
from core.base_classes import BaseConnector

class APIConnector(BaseConnector):
    def connect(self) -> bool:
        # Implementar conexión a API
        pass
    
    def execute(self, query: str, params=None) -> Any:
        # Implementar llamadas a API
        pass
```

### Crear un Nuevo Agente

```python
from core.base_classes import BaseAgent

class CustomAgent(BaseAgent):
    def execute(self, data: Any, task: str = None) -> Any:
        # Implementar lógica personalizada
        if task == "custom_task":
            return self._custom_processing(data)
        return data
    
    def _custom_processing(self, data):
        # Lógica específica del agente
        pass
```

## 📊 Monitoreo y Logging

El sistema incluye logging comprehensivo:

- **Archivo de log**: `workflow_execution.log`
- **Nivel configurable**: INFO, DEBUG, ERROR
- **Métricas de agentes**: Estadísticas de transformaciones
- **Historial de ejecución**: Seguimiento de workflows

### Ver Estadísticas

```python
# Estadísticas del transformador
stats = transformer.get_transformation_stats()
print(f"Transformaciones: {stats['total_transformations']}")
print(f"Tasa de éxito: {stats['success_rate']:.1f}%")

# Información del workflow
info = orchestrator.get_workflow_info()
print(f"Pasos: {info['steps_count']}")
print(f"Agentes registrados: {info['registered_agents']}")
```

## 🔄 Flujo de Datos

1. **Entrada**: Datos iniciales proporcionados al workflow
2. **Procesamiento**: Cada agente procesa y transforma los datos
3. **Encadenamiento**: La salida de un agente se convierte en entrada del siguiente
4. **Salida**: Resultado final del último agente en la secuencia

```
Datos Iniciales → Agente 1 → Agente 2 → ... → Resultado Final
```

## 🛠️ Configuración Avanzada

### Parámetros de Agentes

```json
{
  "agents": {
    "DataExtractor": {
      "config": {
        "cache_enabled": true,
        "cache_ttl": 300,
        "timeout": 30
      }
    }
  }
}
```

### Configuración de Conectores

```json
{
  "connectors": {
    "sql": {
      "type": "SQLConnector",
      "config": {
        "host": "localhost",
        "port": 5432,
        "connection_timeout": 30
      }
    }
  }
}
```

## 🚨 Manejo de Errores

El sistema incluye manejo robusto de errores:

- **Validación de configuración**: Verificación de archivos JSON
- **Manejo de conexiones**: Reintentos automáticos
- **Errores de agentes**: Logging detallado y recuperación
- **Timeouts**: Límites de tiempo configurables

## 🔮 Próximas Funcionalidades

- [ ] Conectores adicionales (MongoDB, Redis, HTTP APIs)
- [ ] Agentes especializados (ML, análisis de texto, validación)
- [ ] Dashboard web para monitoreo
- [ ] Paralelización de agentes
- [ ] Persistencia de estado de workflows
- [ ] Integración con sistemas de colas (Celery, RQ)

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver archivo LICENSE para más detalles.

## 🤝 Contribución

Las contribuciones son bienvenidas. Por favor:

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/nueva-funcionalidad`)
3. Commit tus cambios (`git commit -am 'Agregar nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Abre un Pull Request

## 📞 Soporte

Para preguntas o problemas, por favor abre un issue en el repositorio del proyecto.

---

**Sistema de Gestión de Workflows de Agentes v1.0.0**
*Orquestación inteligente para procesamiento de datos automatizado*