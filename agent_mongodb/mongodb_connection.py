import os
from typing import Optional
from pymongo import MongoClient
from pymongo.database import Database
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from dotenv import load_dotenv
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MongoDBConnection:
    """
    Clase Singleton para manejar la conexión a MongoDB.
    Garantiza que solo exista una instancia de conexión en toda la aplicación.
    """
    
    _instance: Optional['MongoDBConnection'] = None
    _client: Optional[MongoClient] = None
    _database: Optional[Database] = None
    
    def __new__(cls) -> 'MongoDBConnection':
        """
        Implementación del patrón Singleton.
        Retorna la misma instancia si ya existe.
        """
        if cls._instance is None:
            cls._instance = super(MongoDBConnection, cls).__new__(cls)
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
        self._database_name = os.getenv('MONGODB_DATABASE', 'test')
        self._username = os.getenv('MONGODB_USERNAME')
        self._password = os.getenv('MONGODB_PASSWORD')
        self._uri = os.getenv('MONGODB_URI')
        
        logger.info("Configuración de MongoDB inicializada")
    
    def connect(self) -> bool:
        """
        Establece la conexión a MongoDB.
        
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
                
                # Obtener la base de datos
                self._database = self._client[self._database_name]
                
                logger.info(f"Conexión exitosa a la base de datos '{self._database_name}'")
                return True
                
        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
            logger.error(f"Error al conectar a MongoDB: {e}")
            self._client = None
            self._database = None
            return False
        except Exception as e:
            logger.error(f"Error inesperado: {e}")
            self._client = None
            self._database = None
            return False
    
    def get_database(self) -> Optional[Database]:
        """
        Retorna la instancia de la base de datos.
        Si no hay conexión, intenta conectar primero.
        
        Returns:
            Database: Instancia de la base de datos o None si no se pudo conectar.
        """
        if self._database is None:
            if not self.connect():
                return None
        return self._database
    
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
            self._database = None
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
    
    def get_collection(self, collection_name: str):
        """
        Retorna una colección específica de la base de datos.
        
        Args:
            collection_name (str): Nombre de la colección.
            
        Returns:
            Collection: Instancia de la colección o None si no hay conexión.
        """
        database = self.get_database()
        if database is not None:
            return database[collection_name]
        return None
    
    def list_collections(self) -> list:
        """
        Lista todas las colecciones en la base de datos.
        
        Returns:
            list: Lista de nombres de colecciones.
        """
        database = self.get_database()
        if database is not None:
            return database.list_collection_names()
        return []
    
    @classmethod
    def reset_instance(cls) -> None:
        """
        Método para resetear la instancia singleton (útil para testing).
        """
        if cls._instance:
            cls._instance.close_connection()
        cls._instance = None


# Función de conveniencia para obtener la conexión
def get_mongodb_connection() -> MongoDBConnection:
    """
    Función de conveniencia para obtener la instancia singleton de MongoDB.
    
    Returns:
        MongoDBConnection: Instancia singleton de la conexión.
    """
    return MongoDBConnection()


# Función de conveniencia para obtener la base de datos directamente
def get_database() -> Optional[Database]:
    """
    Función de conveniencia para obtener la base de datos directamente.
    
    Returns:
        Database: Instancia de la base de datos o None si no se pudo conectar.
    """
    connection = get_mongodb_connection()
    return connection.get_database()


# Función de conveniencia para obtener una colección directamente
def get_collection(collection_name: str):
    """
    Función de conveniencia para obtener una colección directamente.
    
    Args:
        collection_name (str): Nombre de la colección.
        
    Returns:
        Collection: Instancia de la colección o None si no hay conexión.
    """
    connection = get_mongodb_connection()
    return connection.get_collection(collection_name)