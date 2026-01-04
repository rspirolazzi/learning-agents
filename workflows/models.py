from pydantic import BaseModel
from typing import List, Optional

class Producto(BaseModel):
    id: Optional[int] = None
    nombre: str
    descripcion: str
    precio: float
    stock: int
    categoria: str

class Cliente(BaseModel):
    id: Optional[int] = None
    nombre: str
    email: str
    telefono: str

# Base de datos simulada
productos_db = [
    {"id": 1, "nombre": "Martillo", "descripcion": "Martillo de carpintero", "precio": 25.99, "stock": 10, "categoria": "herramientas"},
    {"id": 2, "nombre": "Tornillos", "descripcion": "Tornillos para madera 3x20mm", "precio": 15.50, "stock": 100, "categoria": "ferreteria"},
    {"id": 3, "nombre": "Taladro", "descripcion": "Taladro eléctrico 500W", "precio": 89.99, "stock": 5, "categoria": "herramientas"}
]

clientes_db = [
    {"id": 1, "nombre": "Juan Pérez", "email": "juan@email.com", "telefono": "123456789"},
    {"id": 2, "nombre": "María García", "email": "maria@email.com", "telefono": "987654321"}
]