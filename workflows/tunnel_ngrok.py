from ngrok import ngrok
import os
import time
import requests
from dotenv import load_dotenv
load_dotenv()

def start_ngrok_tunnel(port=None):
    """Inicia el túnel ngrok y mantiene la conexión activa"""
    if port is None:
        port = int(os.getenv("NGROK_PORT", 8000))
    
    try:
        # Autenticar ngrok
        ngrok.set_auth_token(os.getenv("NGROK_AUTH_TOKEN"))
        
        # Crear túnel
        tunnel = ngrok.connect(port)
        print(f"🚀 ngrok tunnel URL: {tunnel.url()}")
        print(f"📍 FastAPI docs disponibles en: {tunnel.url()}/docs")
        print(f"🔗 Redoc disponible en: {tunnel.url()}/redoc")
        print(f"📡 Túnel conectado al puerto local: {port}")
        
        # Verificar si el servicio local está corriendo
        try:
            response = requests.get(f"http://localhost:{port}", timeout=5)
            print(f"✅ Servicio local detectado en puerto {port}")
        except requests.exceptions.RequestException:
            print(f"⚠️  Servicio local no detectado en puerto {port}")
            print(f"💡 Asegúrate de que tu FastAPI esté corriendo en el puerto {port}")

        # Keep the script running to maintain the tunnel
        try:
            print("\n🔄 Túnel ngrok activo. Presiona Ctrl+C para detener...")
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n🛑 Deteniendo túnel ngrok...")
        finally:
            ngrok.disconnect(tunnel.url())
            print("✅ Túnel ngrok desconectado")
            
        return tunnel
    except Exception as e:
        print(f"❌ Error al crear túnel ngrok: {e}")
        return None

if __name__ == "__main__":
    start_ngrok_tunnel()