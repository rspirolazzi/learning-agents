"""
MongoDB Connection Singleton Module

Este módulo proporciona una conexión singleton a MongoDB utilizando pymongo.
La configuración se obtiene de variables de entorno definidas en un archivo .env
"""

import os
import logging
from typing import Optional
from pymongo import MongoClient
from pymongo.database import Database
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from dotenv import load_dotenv

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Cargar variables de entorno
load_dotenv()


class MongoDBConnection:
    """
    Clase singleton para manejar la conexión a MongoDB
    """
    _instance: Optional['MongoDBConnection'] = None
    _client: Optional[MongoClient] = None
    _database: Optional[Database] = None

    def __new__(cls) -> 'MongoDBConnection':
        """
        Implementa el patrón singleton
        """
        if cls._instance is None:
            cls._instance = super(MongoDBConnection, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        """
        Inicializa la conexión si no existe
        """
        if self._client is None:
            self._connect()

    def _connect(self) -> None:
        """
        Establece la conexión a MongoDB usando variables de entorno
        """
        try:
            # Obtener configuración de variables de entorno
            mongo_uri = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/')
            database_name = os.getenv('MONGODB_DATABASE', 'default_db')
            
            # Configuración adicional opcional
            max_pool_size = int(os.getenv('MONGODB_MAX_POOL_SIZE', '10'))
            server_selection_timeout = int(os.getenv('MONGODB_SERVER_SELECTION_TIMEOUT', '5000'))
            
            logger.info(f"Conectando a MongoDB: {mongo_uri}")
            
            # Crear cliente MongoDB
            self._client = MongoClient(
                mongo_uri,
                maxPoolSize=max_pool_size,
                serverSelectionTimeoutMS=server_selection_timeout,
                connectTimeoutMS=5000,
                socketTimeoutMS=5000,
            )
            
            # Verificar conexión
            self._client.admin.command('ping')
            logger.info("Conexión a MongoDB establecida exitosamente")
            
            # Obtener base de datos
            self._database = self._client[database_name]
            logger.info(f"Base de datos seleccionada: {database_name}")
            
        except ConnectionFailure as e:
            logger.error(f"Error de conexión a MongoDB: {e}")
            raise
        except ServerSelectionTimeoutError as e:
            logger.error(f"Timeout al conectar a MongoDB: {e}")
            raise
        except Exception as e:
            logger.error(f"Error inesperado al conectar a MongoDB: {e}")
            raise

    def get_client(self) -> MongoClient:
        """
        Retorna el cliente MongoDB
        
        Returns:
            MongoClient: Cliente de MongoDB
        """
        if self._client is None:
            self._connect()
        return self._client

    def get_database(self) -> Database:
        """
        Retorna la base de datos MongoDB
        
        Returns:
            Database: Base de datos de MongoDB
        """
        if self._database is None:
            self._connect()
        return self._database

    def get_collection(self, collection_name: str):
        """
        Retorna una colección específica
        
        Args:
            collection_name (str): Nombre de la colección
            
        Returns:
            Collection: Colección de MongoDB
        """
        database = self.get_database()
        return database[collection_name]

    def close_connection(self) -> None:
        """
        Cierra la conexión a MongoDB
        """
        if self._client:
            self._client.close()
            logger.info("Conexión a MongoDB cerrada")
            self._client = None
            self._database = None

    def is_connected(self) -> bool:
        """
        Verifica si hay una conexión activa a MongoDB
        
        Returns:
            bool: True si está conectado, False en caso contrario
        """
        try:
            if self._client:
                self._client.admin.command('ping')
                return True
        except Exception:
            pass
        return False

    def health_check(self) -> dict:
        """
        Realiza un chequeo de salud de la conexión
        
        Returns:
            dict: Información del estado de la conexión
        """
        try:
            if self._client:
                # Ping al servidor
                self._client.admin.command('ping')
                
                # Obtener información del servidor
                server_info = self._client.server_info()
                
                return {
                    'status': 'healthy',
                    'connected': True,
                    'server_version': server_info.get('version'),
                    'database': self._database.name if self._database else None
                }
        except Exception as e:
            return {
                'status': 'unhealthy',
                'connected': False,
                'error': str(e)
            }


# Instancia global del singleton
mongodb_connection = MongoDBConnection()


def get_mongodb_client() -> MongoClient:
    """
    Función de conveniencia para obtener el cliente MongoDB
    
    Returns:
        MongoClient: Cliente de MongoDB
    """
    return mongodb_connection.get_client()


def get_mongodb_database() -> Database:
    """
    Función de conveniencia para obtener la base de datos MongoDB
    
    Returns:
        Database: Base de datos de MongoDB
    """
    return mongodb_connection.get_database()


def get_mongodb_collection(collection_name: str):
    """
    Función de conveniencia para obtener una colección MongoDB
    
    Args:
        collection_name (str): Nombre de la colección
        
    Returns:
        Collection: Colección de MongoDB
    """
    return mongodb_connection.get_collection(collection_name)


# Ejemplo de uso
if __name__ == "__main__":
    try:
        # Obtener conexión
        db = get_mongodb_database()
        print(f"Conectado a la base de datos: {db.name}")
        
        # Realizar health check
        health = mongodb_connection.health_check()
        print(f"Estado de salud: {health}")
        
        # Ejemplo de uso de colección
        collection = get_mongodb_collection("test_collection")
        print(f"Colección obtenida: {collection.name}")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        # Cerrar conexión al finalizar
        mongodb_connection.close_connection()