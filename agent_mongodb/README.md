# MongoDB + OpenAI Connection Singleton con Sistema Dual de Bases de Datos

Este proyecto implementa un sistema completo de conexión singleton para MongoDB y OpenAI API, con **dos bases de datos separadas**: una para datos de clientes/negocio y otra para conversaciones de ChatGPT con seguimiento detallado de tokens y costos.

## 🗄️ Arquitectura de Bases de Datos

### Base de Datos de Cliente (`database`)
- 🏢 **Datos de negocio**: clientes, productos, transacciones
- 📊 **Queries operacionales**: consultas de la aplicación principal
- 🔍 **Colecciones**: clients, orders, products, etc.

### Base de Datos de Chats (`chats_db`)
- 💬 **Conversaciones con ChatGPT**: historial completo
- 📈 **Métricas detalladas**: tokens, costos, estadísticas
- 💰 **Seguimiento de costos**: costo por conversación y total
- 📊 **Analytics**: patrones de uso, modelos más utilizados

## Características

### MongoDB Connection Dual
- ✅ **Dos bases de datos separadas**: Cliente y Chats
- ✅ **Patrón Singleton**: Garantiza una única instancia de conexión
- ✅ **Configuración por variables de entorno**: Fácil configuración mediante archivo `.env`
- ✅ **Soporte para autenticación**: Compatible con MongoDB local y MongoDB Atlas
- ✅ **Manejo de errores robusto**: Reconexión automática y logging detallado

### OpenAI Connection
- ✅ **Integración completa con OpenAI API**: ChatGPT, GPT-4, embeddings
- ✅ **Patrón Singleton**: Una sola instancia para toda la aplicación
- ✅ **Manejo de conversaciones**: Historial y contexto automático
- ✅ **Conteo de tokens**: Optimización de costos
- ✅ **Cálculo de costos**: Estimación precisa por modelo
- ✅ **Streaming support**: Respuestas en tiempo real

### Agente Inteligente con Seguimiento
- ✅ **Integración MongoDB + OpenAI**: Combina ambos servicios
- ✅ **Seguimiento de costos**: Registro detallado de tokens y gastos
- ✅ **Bases de datos separadas**: Datos de negocio vs conversaciones
- ✅ **Memoria conversacional**: Recuerda conversaciones anteriores
- ✅ **Analytics avanzado**: Estadísticas de uso y patrones

### Aplicación Streamlit
- ✅ **Interfaz web moderna**: Chat interactivo con ChatGPT
- ✅ **Panel de control**: Configuración de modelos, temperatura, tokens
- ✅ **Visualización de costos**: Tokens y gastos en tiempo real
- ✅ **Información de bases de datos**: Estado de conexiones duales
- ✅ **Estadísticas en vivo**: Métricas de conversación

## Instalación

1. Clona o descarga los archivos del proyecto
2. Instala las dependencias:

```bash
pip install -r requirements.txt
```

3. Configura las variables de entorno en el archivo `.env`

## Configuración

### Variables de entorno (.env)

```env
# Configuración de MongoDB - Sistema Dual
MONGODB_HOST=localhost
MONGODB_PORT=27017

# Base de datos para clientes (queries de negocio)
MONGODB_DATABASE_CLIENTE=database

# Base de datos para chats (conversaciones con ChatGPT)
MONGODB_DATABASE_CHATS=chats_db

MONGODB_USERNAME=tu_usuario
MONGODB_PASSWORD=tu_password

# Para MongoDB Atlas
MONGODB_URI=mongodb+srv://usuario:password@cluster.mongodb.net/

# Configuración de OpenAI
OPENAI_API_KEY=tu_api_key_aqui
OPENAI_MODEL=gpt-3.5-turbo
OPENAI_MAX_TOKENS=1000
OPENAI_TEMPERATURE=0.7
```

## Uso Básico

### 1. Sistema Dual de Bases de Datos

```python
from dual_database_connection import get_cliente_collection, get_chats_collection

# Base de datos de clientes
clientes = get_cliente_collection('clients')

# Base de datos de chats
conversaciones = get_chats_collection('conversations')
```

### 2. Aplicación Streamlit con Seguimiento

```bash
# Ejecutar aplicación web
streamlit run app.py
```

### 3. Backend Integrado

```python
from app_backend import get_chat_backend

backend = get_chat_backend()

# Chat con seguimiento automático de costos
result = backend.send_message(
    message="Hola ChatGPT",
    conversation_history=[],
    model="gpt-3.5-turbo"
)

print(f"Respuesta: {result['response']}")
print(f"Tokens: {result['usage']['total_tokens']}")
print(f"Costo: ${result['estimated_cost']:.6f}")
```

## Archivos del proyecto

### Core
- `dual_database_connection.py`: Conexión dual a MongoDB (nueva)
- `mongodb_connection.py`: Conexión singleton original
- `openai_connection.py`: Conexión singleton a OpenAI
- `app_backend.py`: Backend con seguimiento de costos (actualizado)

### Aplicación Web
- `app.py`: Interfaz Streamlit con métricas
- `run_app.py`: Script de inicio automático

### Ejemplos
- `example_dual_database.py`: Ejemplos del sistema dual (nuevo)
- `example.py`: Ejemplos de MongoDB
- `example_openai.py`: Ejemplos de OpenAI
- `example_agent.py`: Ejemplos del agente inteligente

### Configuración
- `requirements.txt`: Dependencias del proyecto
- `.env`: Variables de entorno
- `README.md`: Documentación
- `STREAMLIT_GUIDE.md`: Guía de la aplicación web

## Ejemplos de uso

### Ejecutar ejemplos

```bash
# Ejemplos del sistema dual
python example_dual_database.py

# Aplicación web completa
python run_app.py

# Ejemplos individuales
python example.py
python example_openai.py
python example_agent.py
```

### Estructura de conversaciones en la base de datos

```json
{
  "session_id": "SESSION_001",
  "messages": [
    {"role": "user", "content": "Hola"},
    {"role": "assistant", "content": "¡Hola! ¿Cómo puedo ayudarte?"}
  ],
  "created_at": "2025-10-07T10:00:00Z",
  "updated_at": "2025-10-07T10:05:00Z",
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
    "system_prompt": "Eres un asistente útil."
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
```

### Query a base de datos de clientes

```python
# Buscar clientes activos
backend = get_chat_backend()
clientes = backend.query_cliente_database('clients', {"activo": True}, limit=10)

# Obtener datos específicos de un cliente
client_data = backend.get_client_data("CLI_001")
```

## Características Avanzadas

### 1. Seguimiento de Costos
```python
# Cada conversación registra automáticamente:
# - Tokens utilizados (prompt + completion)
# - Costo estimado por modelo
# - Fecha y hora de la conversación
# - Configuración utilizada
```

### 2. Analytics de Conversaciones
```python
# Estadísticas disponibles:
# - Total de conversaciones
# - Suma de tokens utilizados
# - Costo total acumulado
# - Modelos más utilizados
# - Promedio de mensajes por conversación
```

### 3. Separación de Datos
```python
# Base de Cliente: Datos de negocio y operaciones
# Base de Chats: Conversaciones, tokens, costos, analytics
```

## 💰 Seguimiento de Costos por Modelo

| Modelo | Input (por 1K tokens) | Output (por 1K tokens) |
|--------|---------------------|----------------------|
| gpt-3.5-turbo | $0.0015 | $0.002 |
| gpt-4 | $0.03 | $0.06 |
| gpt-4-turbo | $0.01 | $0.03 |
| gpt-4o | $0.005 | $0.015 |
| gpt-4o-mini | $0.00015 | $0.0006 |

## Dependencias

- `pymongo`: Driver oficial de MongoDB
- `python-dotenv`: Variables de entorno
- `openai`: Cliente oficial de OpenAI
- `tiktoken`: Conteo de tokens
- `streamlit`: Aplicación web
- `pandas`: Análisis de datos

## Compatibilidad

- Python 3.7+
- MongoDB 3.6+
- OpenAI API (GPT-3.5, GPT-4, embeddings)

## Casos de uso

1. **Aplicaciones empresariales**: Datos de negocio separados de logs de IA
2. **Control de costos**: Seguimiento detallado de gastos en OpenAI
3. **Analytics de IA**: Patrones de uso y optimización
4. **Compliance**: Auditoría de conversaciones y costos
5. **Desarrollo**: Diferentes entornos para datos vs logs

## Solución de problemas

### MongoDB
1. **Conexión dual**: Verifica que ambas bases de datos estén accesibles
2. **Permisos**: Asegúrate de tener permisos en ambas bases
3. **Configuración**: Revisa las variables de entorno para ambas DBs

### OpenAI
1. **API Key**: Verifica que `OPENAI_API_KEY` esté configurada
2. **Límites**: Respeta los límites de rate de la API
3. **Costos**: Monitore los gastos con el seguimiento automático

### Aplicación Streamlit
1. **Dependencias**: `pip install -r requirements.txt`
2. **Puerto**: La app corre en http://localhost:8501
3. **Logs**: Revisa la consola para errores de conexión

## Contribuir

Este proyecto está diseñado para ser extensible:

1. Agregar nuevos tipos de analytics
2. Implementar alertas de costos
3. Crear dashboards avanzados
4. Integrar más modelos de IA
5. Agregar exportación de datos

## Licencia

Proyecto de ejemplo para fines educativos y de desarrollo empresarial.