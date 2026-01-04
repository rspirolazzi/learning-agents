import os
from typing import Optional, Dict, Any
from pymongo import MongoClient
from pymongo.database import Database
from pymongo.collection import Collection
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from dotenv import load_dotenv
import logging
from datetime import datetime

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DualDatabaseConnection:
    """
    Clase Singleton para manejar conexiones a dos bases de datos:
    - Base de datos de clientes (para queries de negocio)
    - Base de datos de chats (para conversaciones con ChatGPT)
    """
    
    _instance: Optional['DualDatabaseConnection'] = None
    _client: Optional[MongoClient] = None
    _database_cliente: Optional[Database] = None
    _database_chats: Optional[Database] = None
    
    def __new__(cls) -> 'DualDatabaseConnection':
        """
        Implementación del patrón Singleton.
        Retorna la misma instancia si ya existe.
        """
        if cls._instance is None:
            cls._instance = super(DualDatabaseConnection, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self) -> None:
        """
        Inicializa la conexión a MongoDB cargando las variables de entorno.
        """
        # Cargar variables de entorno
        load_dotenv()
        
        self._host = os.getenv('MONGODB_HOST', 'localhost')
        self._port = int(os.getenv('MONGODB_PORT', 27017))
        self._database_cliente_name = os.getenv('MONGODB_DATABASE_CLIENTE', 'database')
        self._database_chats_name = os.getenv('MONGODB_DATABASE_CHATS', 'chats_db')
        self._username = os.getenv('MONGODB_USERNAME')
        self._password = os.getenv('MONGODB_PASSWORD')
        self._uri = os.getenv('MONGODB_URI')
        
        logger.info("Configuración de MongoDB inicializada para dual database")
    
    def connect(self) -> bool:
        """
        Establece la conexión a MongoDB y ambas bases de datos.
        
        Returns:
            bool: True si la conexión es exitosa, False en caso contrario.
        """
        try:
            if self._client is None:
                # Si hay una URI completa, usarla (útil para MongoDB Atlas)
                if self._uri:
                    self._client = MongoClient(self._uri, serverSelectionTimeoutMS=5000)
                    logger.info("Conectando usando URI completa")
                else:
                    # Construir la URI basada en host, puerto y credenciales
                    if self._username and self._password:
                        uri = f"mongodb://{self._username}:{self._password}@{self._host}:{self._port}/"
                        logger.info(f"Conectando con autenticación a {self._host}:{self._port}")
                    else:
                        uri = f"mongodb://{self._host}:{self._port}/"
                        logger.info(f"Conectando sin autenticación a {self._host}:{self._port}")
                    
                    self._client = MongoClient(uri, serverSelectionTimeoutMS=5000)
                
                # Verificar la conexión
                self._client.admin.command('ping')
                
                # Obtener ambas bases de datos
                self._database_cliente = self._client[self._database_cliente_name]
                self._database_chats = self._client[self._database_chats_name]
                
                logger.info(f"Conexión exitosa a las bases de datos:")
                logger.info(f"  - Cliente: '{self._database_cliente_name}'")
                logger.info(f"  - Chats: '{self._database_chats_name}'")
                return True
                
        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
            logger.error(f"Error al conectar a MongoDB: {e}")
            self._client = None
            self._database_cliente = None
            self._database_chats = None
            return False
        except Exception as e:
            logger.error(f"Error inesperado: {e}")
            self._client = None
            self._database_cliente = None
            self._database_chats = None
            return False
    
    def get_cliente_database(self) -> Optional[Database]:
        """
        Retorna la instancia de la base de datos de clientes.
        Si no hay conexión, intenta conectar primero.
        
        Returns:
            Database: Instancia de la base de datos de clientes o None si no se pudo conectar.
        """
        if self._database_cliente is None:
            if not self.connect():
                return None
        return self._database_cliente
    
    def get_chats_database(self) -> Optional[Database]:
        """
        Retorna la instancia de la base de datos de chats.
        Si no hay conexión, intenta conectar primero.
        
        Returns:
            Database: Instancia de la base de datos de chats o None si no se pudo conectar.
        """
        if self._database_chats is None:
            if not self.connect():
                return None
        return self._database_chats
    
    def get_client(self) -> Optional[MongoClient]:
        """
        Retorna el cliente de MongoDB.
        Si no hay conexión, intenta conectar primero.
        
        Returns:
            MongoClient: Instancia del cliente o None si no se pudo conectar.
        """
        if self._client is None:
            if not self.connect():
                return None
        return self._client
    
    def close_connection(self) -> None:
        """
        Cierra la conexión a MongoDB.
        """
        if self._client:
            self._client.close()
            self._client = None
            self._database_cliente = None
            self._database_chats = None
            logger.info("Conexión a MongoDB cerrada")
    
    def is_connected(self) -> bool:
        """
        Verifica si la conexión está activa.
        
        Returns:
            bool: True si está conectado, False en caso contrario.
        """
        if self._client is None:
            return False
        
        try:
            self._client.admin.command('ping')
            return True
        except Exception:
            return False
    
    def get_cliente_collection(self, collection_name: str) -> Optional[Collection]:
        """
        Retorna una colección específica de la base de datos de clientes.
        
        Args:
            collection_name (str): Nombre de la colección.
            
        Returns:
            Collection: Instancia de la colección o None si no hay conexión.
        """
        database = self.get_cliente_database()
        if database is not None:
            return database[collection_name]
        return None
    
    def get_chats_collection(self, collection_name: str) -> Optional[Collection]:
        """
        Retorna una colección específica de la base de datos de chats.
        
        Args:
            collection_name (str): Nombre de la colección.
            
        Returns:
            Collection: Instancia de la colección o None si no hay conexión.
        """
        database = self.get_chats_database()
        if database is not None:
            return database[collection_name]
        return None
    
    def list_cliente_collections(self) -> list:
        """
        Lista todas las colecciones en la base de datos de clientes.
        
        Returns:
            list: Lista de nombres de colecciones.
        """
        database = self.get_cliente_database()
        if database is not None:
            return database.list_collection_names()
        return []
    
    def list_chats_collections(self) -> list:
        """
        Lista todas las colecciones en la base de datos de chats.
        
        Returns:
            list: Lista de nombres de colecciones.
        """
        database = self.get_chats_database()
        if database is not None:
            return database.list_collection_names()
        return []
    
    def get_database_info(self) -> Dict[str, Any]:
        """
        Obtiene información sobre ambas bases de datos.
        
        Returns:
            Dict: Información de las bases de datos
        """
        info = {
            "connected": self.is_connected(),
            "cliente_db": {
                "name": self._database_cliente_name,
                "collections": self.list_cliente_collections() if self.is_connected() else []
            },
            "chats_db": {
                "name": self._database_chats_name,
                "collections": self.list_chats_collections() if self.is_connected() else []
            }
        }
        return info
    
    @classmethod
    def reset_instance(cls) -> None:
        """
        Método para resetear la instancia singleton (útil para testing).
        """
        if cls._instance:
            cls._instance.close_connection()
        cls._instance = None


# Instancia global para usar en toda la aplicación
_dual_db_instance = None

def get_dual_database_connection() -> DualDatabaseConnection:
    """
    Función de conveniencia para obtener la instancia singleton de la conexión dual.
    
    Returns:
        DualDatabaseConnection: Instancia singleton de la conexión dual.
    """
    global _dual_db_instance
    if _dual_db_instance is None:
        _dual_db_instance = DualDatabaseConnection()
    return _dual_db_instance


# Funciones de conveniencia para obtener colecciones específicas
def get_cliente_collection(collection_name: str) -> Optional[Collection]:
    """
    Función de conveniencia para obtener una colección de la base de datos de clientes.
    
    Args:
        collection_name (str): Nombre de la colección.
        
    Returns:
        Collection: Instancia de la colección o None si no hay conexión.
    """
    connection = get_dual_database_connection()
    return connection.get_cliente_collection(collection_name)


def get_chats_collection(collection_name: str) -> Optional[Collection]:
    """
    Función de conveniencia para obtener una colección de la base de datos de chats.
    
    Args:
        collection_name (str): Nombre de la colección.
        
    Returns:
        Collection: Instancia de la colección o None si no hay conexión.
    """
    connection = get_dual_database_connection()
    return connection.get_chats_collection(collection_name)


def get_cliente_database() -> Optional[Database]:
    """
    Función de conveniencia para obtener la base de datos de clientes.
    
    Returns:
        Database: Instancia de la base de datos de clientes.
    """
    connection = get_dual_database_connection()
    return connection.get_cliente_database()


def get_chats_database() -> Optional[Database]:
    """
    Función de conveniencia para obtener la base de datos de chats.
    
    Returns:
        Database: Instancia de la base de datos de chats.
    """
    connection = get_dual_database_connection()
    return connection.get_chats_database()