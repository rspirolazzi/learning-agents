from fastapi import FastAPI
import uvicorn
import os

# Importar routers
from routers import productos, clientes, dashboard, whatsapp

# FastAPI app
app = FastAPI(
    title="Ferretería API",
    description="API para gestión de ferretería con arquitectura modular",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Incluir routers
app.include_router(dashboard.router)
app.include_router(productos.router)
app.include_router(clientes.router)
app.include_router(whatsapp.router)

# Endpoint raíz
@app.get("/", tags=["root"])
def root():
    return {
        "message": "🏪 Bienvenido a la API de Ferretería",
        "version": "2.0.0",
        "documentacion": "/docs",
        "redoc": "/redoc",
        "endpoints_disponibles": [
            "/dashboard - Estadísticas y resumen",
            "/productos - Gestión de productos",
            "/clientes - Gestión de clientes",
            "/ws - Webhooks de WhatsApp"
        ]
    }

# Health check
@app.get("/health", tags=["system"])
def health_check():
    return {"status": "healthy", "message": "API funcionando correctamente"}

def run_fastapi():
    """Ejecuta la aplicación FastAPI"""
    port = int(os.getenv("NGROK_PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
