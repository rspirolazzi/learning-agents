# WhatsApp WebSocket Client

Este proyecto contiene un cliente para conectarse a WhatsApp a través de Meta Business API usando WebSocket.

## Configuración

1. **Instalar dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configurar variables de entorno:**
   
   Edita el archivo `.env` en el directorio raíz del proyecto con tus credenciales de Meta:
   
   ```env
   META_ACCESS_TOKEN=tu_token_de_acceso_aquí
   PHONE_NUMBER_ID=tu_id_de_numero_aquí
   WEBHOOK_VERIFY_TOKEN=tu_token_de_verificacion_aquí
   BUSINESS_ACCOUNT_ID=tu_id_de_cuenta_de_negocio_aquí
   ```

## Obtener Credenciales de Meta

1. Ve a [Meta for Developers](https://developers.facebook.com/)
2. Crea una aplicación de WhatsApp Business
3. Obtén el token de acceso y los IDs necesarios
4. Configura el webhook para recibir mensajes

## Uso

### Uso básico:

```python
import asyncio
from whatsapp_client import create_whatsapp_client

async def main():
    # Crear cliente
    client = create_whatsapp_client()
    
    # Configurar manejador de mensajes
    def message_handler(data):
        print(f"Mensaje recibido: {data}")
    
    client.set_message_handler(message_handler)
    
    # Conectar
    await client.connect()

asyncio.run(main())
```

### Enviar mensajes:

```python
await client.send_message("1234567890", "¡Hola desde WhatsApp!")
```

## Estructura del proyecto

```
retail/
├── .env                                    # Variables de entorno
├── requirements.txt                        # Dependencias del proyecto
├── tools/
│   ├── whatsapp_client.py                 # Cliente principal
│   └── README.md                          # Este archivo
├── test/
│   └── test_whatsapp_client.py            # Pruebas
└── examples/
    └── example_usage_whatsapp_client.py   # Ejemplo de uso
```

## Pruebas

Ejecutar las pruebas:

```bash
pytest test/test_whatsapp_client.py -v
```

## Ejemplo de uso

Ejecutar el ejemplo:

```bash
python examples/example_usage_whatsapp_client.py
```

## Características

- ✅ Conexión WebSocket a Meta Business API
- ✅ Manejo de mensajes entrantes
- ✅ Envío de mensajes
- ✅ Manejo de errores
- ✅ Logging configurado
- ✅ Pruebas unitarias
- ✅ Configuración por variables de entorno

## Notas importantes

- Asegúrate de tener configurado correctamente tu webhook en Meta
- El cliente maneja automáticamente la reconexión en caso de errores
- Los logs te ayudarán a debuggear problemas de conexión