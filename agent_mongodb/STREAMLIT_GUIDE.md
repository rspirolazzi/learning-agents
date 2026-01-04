# Guía de inicio rápido para la aplicación ChatGPT con Streamlit

## 🚀 Inicio Rápido

### Opción 1: Script Automático (Recomendado)
```bash
python run_app.py
```

### Opción 2: Manual
1. Instalar dependencias:
```bash
pip install -r requirements.txt
```

2. Ejecutar la aplicación:
```bash
streamlit run app.py
```

## 📋 Requisitos previos

1. **Python 3.7+** instalado
2. **API Key de OpenAI** (obtenerla en https://platform.openai.com/api-keys)
3. **MongoDB** (opcional, para persistencia de conversaciones)

## ⚙️ Configuración

### Variables de entorno (.env)
Asegúrate de que tu archivo `.env` tenga configurada la API key:

```env
OPENAI_API_KEY=tu_api_key_aqui
OPENAI_MODEL=gpt-3.5-turbo
OPENAI_MAX_TOKENS=1000
OPENAI_TEMPERATURE=0.7
```

## 🎯 Características de la aplicación

### Interfaz principal (app.py)
- ✅ **Chat en tiempo real** con ChatGPT
- ✅ **Selección de modelos** (GPT-3.5, GPT-4, etc.)
- ✅ **Configuración de temperatura** y tokens
- ✅ **Prompt del sistema** personalizable
- ✅ **Historial de conversación** persistente
- ✅ **Estadísticas** de uso y tokens
- ✅ **Guardado automático** de conversaciones

### Backend (app_backend.py)
- ✅ **Conexión singleton** a OpenAI
- ✅ **Gestión de conversaciones** con MongoDB
- ✅ **Conteo de tokens** y estimación de costos
- ✅ **Manejo robusto de errores**
- ✅ **Carga y guardado** de conversaciones

## 🔧 Controles de la aplicación

### Barra lateral
- **Modelo**: Selecciona el modelo de OpenAI
- **Temperatura**: Controla la creatividad (0-2)
- **Tokens máximos**: Límite de respuesta
- **Prompt del sistema**: Personaliza el comportamiento
- **Limpiar Chat**: Borra la conversación actual
- **Guardar**: Guarda manualmente la conversación

### Área principal
- **Chat**: Interfaz de conversación
- **Estadísticas**: Métricas de la conversación (opcional)

## 💡 Consejos de uso

1. **Temperatura baja (0.1-0.3)**: Para respuestas más precisas y deterministas
2. **Temperatura alta (0.7-1.0)**: Para respuestas más creativas
3. **Prompt del sistema**: Define el rol del asistente (ej: "Eres un experto en Python")
4. **Tokens**: Ajusta según la longitud de respuesta deseada

## 🐛 Solución de problemas

### Error de conexión OpenAI
- Verifica que `OPENAI_API_KEY` esté configurada correctamente
- Verifica que tengas créditos en tu cuenta de OpenAI

### MongoDB no disponible
- La aplicación funciona sin MongoDB (sin persistencia)
- Para usar MongoDB, asegúrate de que esté ejecutándose

### Error de importaciones
```bash
pip install -r requirements.txt
```

## 🌐 Acceso a la aplicación

Una vez iniciada, la aplicación estará disponible en:
- **URL**: http://localhost:8501
- **Red local**: http://tu_ip:8501

## 📁 Estructura de archivos

```
agent_mongodb/
├── app.py              # Interfaz Streamlit
├── app_backend.py      # Lógica del backend
├── run_app.py          # Script de inicio
├── openai_connection.py # Conexión a OpenAI
├── mongodb_connection.py # Conexión a MongoDB
├── requirements.txt     # Dependencias
├── .env                # Variables de entorno
└── README.md           # Documentación
```

## 🚀 ¡Listo para usar!

Ejecuta `python run_app.py` y comienza a chatear con ChatGPT en tu navegador.