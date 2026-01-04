"""
Ejemplo de uso del módulo MongoDB singleton

Este archivo muestra cómo usar la conexión MongoDB singleton
en diferentes escenarios de uso.
"""

from mongodb import (
    get_mongodb_client,
    get_mongodb_database,
    get_mongodb_collection,
    mongodb_connection
)
from datetime import datetime
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class UserService:
    """
    Ejemplo de servicio que utiliza MongoDB
    """
    
    def __init__(self):
        self.collection = get_mongodb_collection("users")
    
    def create_user(self, user_data: dict) -> str:
        """
        Crea un nuevo usuario
        
        Args:
            user_data (dict): Datos del usuario
            
        Returns:
            str: ID del usuario creado
        """
        try:
            user_data['created_at'] = datetime.utcnow()
            user_data['updated_at'] = datetime.utcnow()
            
            result = self.collection.insert_one(user_data)
            logger.info(f"Usuario creado con ID: {result.inserted_id}")
            
            return str(result.inserted_id)
        except Exception as e:
            logger.error(f"Error al crear usuario: {e}")
            raise
    
    def get_user_by_id(self, user_id: str) -> dict:
        """
        Obtiene un usuario por su ID
        
        Args:
            user_id (str): ID del usuario
            
        Returns:
            dict: Datos del usuario
        """
        try:
            from bson import ObjectId
            user = self.collection.find_one({"_id": ObjectId(user_id)})
            
            if user:
                user['_id'] = str(user['_id'])  # Convertir ObjectId a string
                logger.info(f"Usuario encontrado: {user_id}")
            else:
                logger.warning(f"Usuario no encontrado: {user_id}")
            
            return user
        except Exception as e:
            logger.error(f"Error al obtener usuario: {e}")
            raise
    
    def update_user(self, user_id: str, update_data: dict) -> bool:
        """
        Actualiza un usuario
        
        Args:
            user_id (str): ID del usuario
            update_data (dict): Datos a actualizar
            
        Returns:
            bool: True si se actualizó, False si no
        """
        try:
            from bson import ObjectId
            update_data['updated_at'] = datetime.utcnow()
            
            result = self.collection.update_one(
                {"_id": ObjectId(user_id)},
                {"$set": update_data}
            )
            
            success = result.modified_count > 0
            if success:
                logger.info(f"Usuario actualizado: {user_id}")
            else:
                logger.warning(f"No se pudo actualizar el usuario: {user_id}")
            
            return success
        except Exception as e:
            logger.error(f"Error al actualizar usuario: {e}")
            raise
    
    def delete_user(self, user_id: str) -> bool:
        """
        Elimina un usuario
        
        Args:
            user_id (str): ID del usuario
            
        Returns:
            bool: True si se eliminó, False si no
        """
        try:
            from bson import ObjectId
            result = self.collection.delete_one({"_id": ObjectId(user_id)})
            
            success = result.deleted_count > 0
            if success:
                logger.info(f"Usuario eliminado: {user_id}")
            else:
                logger.warning(f"No se pudo eliminar el usuario: {user_id}")
            
            return success
        except Exception as e:
            logger.error(f"Error al eliminar usuario: {e}")
            raise
    
    def list_users(self, limit: int = 10) -> list:
        """
        Lista usuarios con paginación
        
        Args:
            limit (int): Límite de usuarios a retornar
            
        Returns:
            list: Lista de usuarios
        """
        try:
            users = list(self.collection.find().limit(limit))
            
            # Convertir ObjectId a string
            for user in users:
                user['_id'] = str(user['_id'])
            
            logger.info(f"Se obtuvieron {len(users)} usuarios")
            return users
        except Exception as e:
            logger.error(f"Error al listar usuarios: {e}")
            raise


def example_basic_usage():
    """
    Ejemplo básico de uso de la conexión MongoDB
    """
    print("=== Ejemplo básico de uso ===")
    
    try:
        # Verificar conexión
        if mongodb_connection.is_connected():
            print("✅ Conectado a MongoDB")
        else:
            print("❌ No conectado a MongoDB")
            return
        
        # Obtener información de salud
        health = mongodb_connection.health_check()
        print(f"Estado de salud: {health}")
        
        # Obtener base de datos y colección
        db = get_mongodb_database()
        collection = get_mongodb_collection("test_collection")
        
        print(f"Base de datos: {db.name}")
        print(f"Colección: {collection.name}")
        
        # Insertar documento de prueba
        test_doc = {
            "name": "Documento de prueba",
            "timestamp": datetime.utcnow(),
            "data": {"key": "value"}
        }
        
        result = collection.insert_one(test_doc)
        print(f"Documento insertado con ID: {result.inserted_id}")
        
        # Buscar documento
        found_doc = collection.find_one({"_id": result.inserted_id})
        if found_doc:
            print(f"Documento encontrado: {found_doc['name']}")
        
        # Limpiar - eliminar documento de prueba
        collection.delete_one({"_id": result.inserted_id})
        print("Documento de prueba eliminado")
        
    except Exception as e:
        print(f"Error en ejemplo básico: {e}")


def example_service_usage():
    """
    Ejemplo de uso del servicio de usuarios
    """
    print("\n=== Ejemplo de servicio de usuarios ===")
    
    try:
        user_service = UserService()
        
        # Crear usuario
        user_data = {
            "name": "Juan Pérez",
            "email": "juan@example.com",
            "age": 30
        }
        
        user_id = user_service.create_user(user_data)
        print(f"Usuario creado con ID: {user_id}")
        
        # Obtener usuario
        user = user_service.get_user_by_id(user_id)
        if user:
            print(f"Usuario obtenido: {user['name']} - {user['email']}")
        
        # Actualizar usuario
        update_data = {"age": 31, "city": "Madrid"}
        updated = user_service.update_user(user_id, update_data)
        if updated:
            print("Usuario actualizado exitosamente")
        
        # Listar usuarios
        users = user_service.list_users(5)
        print(f"Total de usuarios encontrados: {len(users)}")
        
        # Limpiar - eliminar usuario de prueba
        deleted = user_service.delete_user(user_id)
        if deleted:
            print("Usuario de prueba eliminado")
        
    except Exception as e:
        print(f"Error en ejemplo de servicio: {e}")


def example_singleton_behavior():
    """
    Ejemplo que demuestra el comportamiento singleton
    """
    print("\n=== Ejemplo de comportamiento singleton ===")
    
    try:
        # Crear múltiples instancias
        from mongodb import MongoDBConnection
        
        conn1 = MongoDBConnection()
        conn2 = MongoDBConnection()
        
        # Verificar que son la misma instancia
        print(f"¿Son la misma instancia? {conn1 is conn2}")
        print(f"ID de conn1: {id(conn1)}")
        print(f"ID de conn2: {id(conn2)}")
        
        # Verificar que los clientes son los mismos
        client1 = conn1.get_client()
        client2 = conn2.get_client()
        
        print(f"¿Son el mismo cliente? {client1 is client2}")
        
    except Exception as e:
        print(f"Error en ejemplo singleton: {e}")


if __name__ == "__main__":
    print("🚀 Iniciando ejemplos de uso de MongoDB\n")
    
    # Ejecutar ejemplos
    example_basic_usage()
    example_service_usage()
    example_singleton_behavior()
    
    print("\n✅ Ejemplos completados")
    
    # Cerrar conexión al finalizar
    mongodb_connection.close_connection()
    print("🔒 Conexión MongoDB cerrada")