# Agents Retail - MongoDB & AI Integration

Este proyecto proporciona conexiones singleton tanto a MongoDB como a APIs de IA (OpenAI/DeepSeek) utilizando Python y variables de entorno.

## 📋 Características

### MongoDB
- **Patrón Singleton**: Garantiza una única instancia de conexión a MongoDB
- **Variables de entorno**: Configuración flexible usando archivos `.env`
- **Gestión de errores**: Manejo robusto de errores de conexión
- **Health checks**: Verificación del estado de la conexión

### OpenAI/DeepSeek API
- **Soporte multi-proveedor**: Compatible con OpenAI, DeepSeek, Ollama y otros
- **Patrón Singleton**: Una única instancia de cliente API
- **Streaming**: Soporte para respuestas en tiempo real
- **Gestión de conversaciones**: Historial y contexto automático
- **Estimación de costos**: Cálculo de costos por proveedor

## 🚀 Instalación

1. **Clonar o descargar los archivos del proyecto**

2. **Crear y activar un entorno virtual**:
```bash
# Crear entorno virtual
python -m venv .venv

# Activar en Windows
.venv\Scripts\activate

# Activar en Linux/Mac
source .venv/bin/activate
```

3. **Instalar dependencias**:
```bash
pip install -r requirements.txt
```

4. **Configurar variables de entorno**:
```bash
# Copiar el archivo de ejemplo
copy .env.example .env

# Editar .env con tus configuraciones
```

## ⚙️ Configuración

### Variables de entorno (.env)

Crea un archivo `.env` basado en `.env.example` y configura las siguientes variables:

```env
# URI de conexión a MongoDB
MONGODB_URI=mongodb://localhost:27017/

# Nombre de la base de datos
MONGODB_DATABASE=agents_retail_db

# Configuración avanzada (opcional)
MONGODB_MAX_POOL_SIZE=10
MONGODB_SERVER_SELECTION_TIMEOUT=5000
```

### Para MongoDB Atlas

Si usas MongoDB Atlas, configura así:

```env
MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/
MONGODB_DATABASE=tu_base_de_datos
```

### Para OpenAI/DeepSeek

Configuración para DeepSeek (recomendado):

```env
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxx
OPENAI_BASE_URL=https://api.deepseek.com/v1
OPENAI_MODEL=deepseek-chat
OPENAI_TEMPERATURE=0.7
```

Para OpenAI oficial:

```env
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxx
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4
```

## 📖 Uso

### MongoDB - Uso básico

```python
from mongodb import get_mongodb_database, get_mongodb_collection

# Obtener la base de datos
db = get_mongodb_database()

# Obtener una colección
users_collection = get_mongodb_collection("users")

# Insertar un documento
result = users_collection.insert_one({
    "name": "Juan Pérez",
    "email": "juan@example.com"
})

print(f"Usuario creado con ID: {result.inserted_id}")
```

### OpenAI/DeepSeek - Uso básico

```python
from openai_client import simple_chat, chat_completion

# Chat simple
response = simple_chat(
    prompt="Explícame qué es el patrón singleton",
    system_message="Eres un profesor de programación experto"
)
print(response)

# Chat con historial
messages = [
    {"role": "system", "content": "Eres un asistente útil"},
    {"role": "user", "content": "¿Cómo funciona MongoDB?"}
]

completion = chat_completion(messages=messages)
print(completion.choices[0].message.content)
```

### Cambiar entre proveedores de IA

```python
from ai_providers import setup_provider

# Usar DeepSeek
setup_provider("deepseek")

# Usar OpenAI
setup_provider("openai")

# Usar Ollama local
setup_provider("ollama")
```

### Asistente con conversación

```python
from example_openai_usage import AIAssistant

assistant = AIAssistant("Eres un experto en Python")

# Conversación con historial
response1 = assistant.chat("¿Qué es una API REST?")
response2 = assistant.chat("¿Cómo implemento una en Python?")

# Obtener resumen
summary = assistant.get_conversation_summary()
```

### Uso con servicios

```python
from mongodb import get_mongodb_collection
from datetime import datetime

class UserService:
    def __init__(self):
        self.collection = get_mongodb_collection("users")
    
    def create_user(self, user_data):
        user_data['created_at'] = datetime.utcnow()
        result = self.collection.insert_one(user_data)
        return str(result.inserted_id)

# Usar el servicio
user_service = UserService()
user_id = user_service.create_user({
    "name": "María García",
    "email": "maria@example.com"
})
```

### Health Check

```python
from mongodb import mongodb_connection

# Verificar estado de la conexión
health = mongodb_connection.health_check()
print(health)

# Verificar si está conectado
if mongodb_connection.is_connected():
    print("✅ MongoDB conectado")
else:
    print("❌ MongoDB desconectado")
```

### Cerrar conexión

```python
from mongodb import mongodb_connection

# Al finalizar la aplicación
mongodb_connection.close_connection()
```

## 🔧 API Reference

### Funciones principales

- `get_mongodb_client()` - Obtiene el cliente MongoDB
- `get_mongodb_database()` - Obtiene la base de datos configurada
- `get_mongodb_collection(name)` - Obtiene una colección específica

### Clase MongoDBConnection

- `is_connected()` - Verifica si hay conexión activa
- `health_check()` - Información del estado de la conexión
- `close_connection()` - Cierra la conexión

## 📝 Ejemplos

### MongoDB
Ejecuta el archivo de ejemplos de MongoDB:

```bash
python example_usage.py
```

### OpenAI/DeepSeek
Ejecuta el archivo de ejemplos de IA:

```bash
python example_openai_usage.py
```

### Configuración de proveedores
Ejecuta el gestor de proveedores:

```bash
python ai_providers.py
```

Estos archivos incluyen:
- **MongoDB**: Uso básico, servicios CRUD, patrón singleton
- **IA**: Chat simple, conversaciones, streaming, asistentes especializados
- **Proveedores**: Configuración automática, estimación de costos, recomendaciones

## 🛠️ Desarrollo

### Estructura del proyecto

```
agents_retail/
├── mongodb.py               # Módulo de conexión MongoDB
├── openai_client.py         # Módulo de conexión OpenAI/DeepSeek
├── ai_providers.py          # Gestor de proveedores de IA
├── example_usage.py         # Ejemplos de MongoDB
├── example_openai_usage.py  # Ejemplos de IA
├── requirements.txt         # Dependencias
├── .env.example            # Plantilla de variables de entorno
├── .env                    # Tu configuración (no versionado)
├── .gitignore              # Archivos a ignorar en git
└── README.md               # Esta documentación
```

### Testing

Para ejecutar tests (cuando los tengas):

```bash
pytest
```

### Linting y formateo

```bash
# Formatear código
black .

# Verificar estilo
flake8 .

# Verificar tipos
mypy .
```

## 🔒 Seguridad

- ⚠️ **Nunca** commitees el archivo `.env` al repositorio
- Usa variables de entorno en producción
- Configura autenticación apropiada en MongoDB
- Usa conexiones SSL/TLS en producción

## 📚 Dependencias principales

### Core
- `pymongo`: Driver oficial de MongoDB para Python
- `openai`: SDK oficial de OpenAI (compatible con DeepSeek y otros)
- `python-dotenv`: Carga variables de entorno desde archivos .env
- `httpx`: Cliente HTTP moderno para Python

### Desarrollo
- `pytest`: Framework de testing
- `black`: Formateador de código
- `flake8`: Linter de código
- `mypy`: Verificador de tipos

## 🔄 Proveedores de IA soportados

- **OpenAI**: GPT-4, GPT-3.5-turbo (oficial)
- **DeepSeek**: deepseek-chat, deepseek-coder (recomendado para código)
- **Ollama**: Modelos locales (llama2, codellama, etc.)
- **OpenRouter**: Múltiples modelos de diferentes proveedores
- **Together AI**: Modelos open source
- **Claude**: Via API compatible (experimental)

## 🤝 Contribución

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver `LICENSE` para más detalles.

## 🐛 Problemas comunes

### Error de conexión

```
pymongo.errors.ServerSelectionTimeoutError
```

**Solución**: Verifica que MongoDB esté ejecutándose y que la URI sea correcta.

### Error de autenticación

```
pymongo.errors.OperationFailure: Authentication failed
```

**Solución**: Verifica las credenciales en el archivo `.env`.

### Módulo no encontrado

```
ModuleNotFoundError: No module named 'pymongo'
```

**Solución**: Instala las dependencias con `pip install -r requirements.txt`.

## 📞 Soporte

Si tienes problemas o preguntas:

1. Revisa la documentación
2. Verifica los ejemplos en `example_usage.py`
3. Consulta los logs para más información sobre errores