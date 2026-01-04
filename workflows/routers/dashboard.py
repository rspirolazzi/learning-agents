from fastapi import APIRouter
from models import productos_db, clientes_db

router = APIRouter(
    prefix="/dashboard",
    tags=["dashboard"],
    responses={404: {"description": "No encontrado"}},
)

@router.get("/")
def dashboard_principal():
    """Dashboard principal con estadísticas generales"""
    return {
        "message": "Bienvenido a la API de Ferretería",
        "version": "1.0.0",
        "estadisticas": {
            "total_productos": len(productos_db),
            "total_clientes": len(clientes_db),
            "valor_total_inventario": sum(p["precio"] * p["stock"] for p in productos_db)
        }
    }

@router.get("/estadisticas")
def obtener_estadisticas():
    """Obtener estadísticas detalladas del negocio"""
    categorias = {}
    valor_total = 0
    productos_sin_stock = 0
    
    for producto in productos_db:
        categoria = producto["categoria"]
        if categoria not in categorias:
            categorias[categoria] = {"cantidad": 0, "valor": 0}
        
        categorias[categoria]["cantidad"] += 1
        categorias[categoria]["valor"] += producto["precio"] * producto["stock"]
        valor_total += producto["precio"] * producto["stock"]
        
        if producto["stock"] == 0:
            productos_sin_stock += 1
    
    return {
        "resumen": {
            "total_productos": len(productos_db),
            "total_clientes": len(clientes_db),
            "valor_total_inventario": round(valor_total, 2),
            "productos_sin_stock": productos_sin_stock
        },
        "por_categoria": categorias
    }

@router.get("/productos-bajo-stock")
def productos_bajo_stock(limite: int = 5):
    """Obtener productos con stock bajo"""
    productos_bajo_stock = [p for p in productos_db if p["stock"] <= limite]
    return {
        "productos_bajo_stock": productos_bajo_stock,
        "total": len(productos_bajo_stock),
        "limite_configurado": limite
    }