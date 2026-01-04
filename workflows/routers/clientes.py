from fastapi import APIRouter, HTTPException
from typing import List
from models import Cliente, clientes_db

router = APIRouter(
    prefix="/clientes",
    tags=["clientes"],
    responses={404: {"description": "Cliente no encontrado"}},
)

@router.get("/", response_model=List[Cliente])
def obtener_clientes():
    """Obtener todos los clientes"""
    return clientes_db

@router.get("/{cliente_id}", response_model=Cliente)
def obtener_cliente(cliente_id: int):
    """Obtener un cliente específico por ID"""
    for cliente in clientes_db:
        if cliente["id"] == cliente_id:
            return cliente
    raise HTTPException(status_code=404, detail="Cliente no encontrado")

@router.post("/", response_model=Cliente)
def crear_cliente(cliente: Cliente):
    """Crear un nuevo cliente"""
    nuevo_id = max([c["id"] for c in clientes_db]) + 1 if clientes_db else 1
    cliente_dict = cliente.dict()
    cliente_dict["id"] = nuevo_id
    clientes_db.append(cliente_dict)
    return cliente_dict

@router.put("/{cliente_id}", response_model=Cliente)
def actualizar_cliente(cliente_id: int, cliente: Cliente):
    """Actualizar un cliente existente"""
    for i, c in enumerate(clientes_db):
        if c["id"] == cliente_id:
            cliente_dict = cliente.dict()
            cliente_dict["id"] = cliente_id
            clientes_db[i] = cliente_dict
            return cliente_dict
    raise HTTPException(status_code=404, detail="Cliente no encontrado")

@router.delete("/{cliente_id}")
def eliminar_cliente(cliente_id: int):
    """Eliminar un cliente"""
    for i, c in enumerate(clientes_db):
        if c["id"] == cliente_id:
            del clientes_db[i]
            return {"message": "Cliente eliminado exitosamente"}
    raise HTTPException(status_code=404, detail="Cliente no encontrado")

@router.get("/buscar/{email}")
def buscar_cliente_por_email(email: str):
    """Buscar cliente por email"""
    for cliente in clientes_db:
        if cliente["email"].lower() == email.lower():
            return cliente
    raise HTTPException(status_code=404, detail="Cliente no encontrado con ese email")