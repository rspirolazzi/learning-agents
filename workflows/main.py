import sys
import os
import uvicorn
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
load_dotenv()

if __name__ == "__main__":
    port = int(os.getenv("NGROK_PORT", 8000))
    
    print(f"🏪 Iniciando Ferretería API en puerto {port} con HOT RELOAD...")
    print(f"📖 Documentación local: http://localhost:{port}/docs")
    print(f"🔗 Redoc: http://localhost:{port}/redoc")
    print(f"🔄 Hot reload activado - los cambios se aplicarán automáticamente")
    print(f"💡 Para exponer públicamente, ejecuta en otra terminal: python tunnel_ngrok.py")
    
    # Ejecutar FastAPI con hot reload
    uvicorn.run(
        "api:app",  # Archivo:variable de la aplicación
        host="0.0.0.0",
        port=port,
        reload=True,  # Hot reload activado
        log_level="info"
    )
    