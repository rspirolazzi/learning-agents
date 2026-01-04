from fastapi import APIRouter, HTTPException
from typing import List
from models import Producto, productos_db

router = APIRouter(
    prefix="/productos",
    tags=["productos"],
    responses={404: {"description": "Producto no encontrado"}},
)

@router.get("/", response_model=List[Producto])
def obtener_productos():
    """Obtener todos los productos de la ferretería"""
    return productos_db

@router.get("/{producto_id}", response_model=Producto)
def obtener_producto(producto_id: int):
    """Obtener un producto específico por ID"""
    for producto in productos_db:
        if producto["id"] == producto_id:
            return producto
    raise HTTPException(status_code=404, detail="Producto no encontrado")

@router.post("/", response_model=Producto)
def crear_producto(producto: Producto):
    """Crear un nuevo producto"""
    nuevo_id = max([p["id"] for p in productos_db]) + 1 if productos_db else 1
    producto_dict = producto.dict()
    producto_dict["id"] = nuevo_id
    productos_db.append(producto_dict)
    return producto_dict

@router.put("/{producto_id}", response_model=Producto)
def actualizar_producto(producto_id: int, producto: Producto):
    """Actualizar un producto existente"""
    for i, p in enumerate(productos_db):
        if p["id"] == producto_id:
            producto_dict = producto.dict()
            producto_dict["id"] = producto_id
            productos_db[i] = producto_dict
            return producto_dict
    raise HTTPException(status_code=404, detail="Producto no encontrado")

@router.delete("/{producto_id}")
def eliminar_producto(producto_id: int):
    """Eliminar un producto"""
    for i, p in enumerate(productos_db):
        if p["id"] == producto_id:
            del productos_db[i]
            return {"message": "Producto eliminado exitosamente"}
    raise HTTPException(status_code=404, detail="Producto no encontrado")

@router.get("/categoria/{categoria}", response_model=List[Producto])
def obtener_productos_por_categoria(categoria: str):
    """Obtener productos filtrados por categoría"""
    productos_filtrados = [p for p in productos_db if p["categoria"].lower() == categoria.lower()]
    return productos_filtrados