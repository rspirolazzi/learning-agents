"""
Ejemplo de uso de la conexión singleton a MongoDB.
Este archivo demuestra cómo usar la clase MongoDBConnection en tu aplicación.
"""

from mongodb_connection import MongoDBConnection, get_database, get_collection
import logging

# Configurar logging para el ejemplo
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def ejemplo_basico():
    """
    Ejemplo básico de uso de la conexión singleton.
    """
    print("=== Ejemplo Básico ===")
    
    # Obtener la instancia singleton
    mongo_conn = MongoDBConnection()
    
    # Verificar conexión
    if mongo_conn.connect():
        print("✅ Conexión exitosa a MongoDB")
        
        # Obtener la base de datos
        db = mongo_conn.get_database()
        if db:
            print(f"📊 Base de datos activa: {db.name}")
            
            # Listar colecciones
            collections = mongo_conn.list_collections()
            print(f"📁 Colecciones disponibles: {collections}")
            
        # Verificar estado de conexión
        if mongo_conn.is_connected():
            print("🔗 Estado: Conectado")
        else:
            print("❌ Estado: Desconectado")
            
    else:
        print("❌ No se pudo conectar a MongoDB")


def ejemplo_con_coleccion():
    """
    Ejemplo de trabajo con una colección específica.
    """
    print("\n=== Ejemplo con Colección ===")
    
    # Usar la función de conveniencia para obtener una colección
    collection = get_collection('usuarios')
    
    if collection is not None:
        print("✅ Colección 'usuarios' obtenida")
        
        # Ejemplo de inserción de documento
        try:
            usuario_ejemplo = {
                "nombre": "Juan Pérez",
                "email": "juan@ejemplo.com",
                "edad": 30
            }
            
            # Insertar documento (descomenta para probar)
            # result = collection.insert_one(usuario_ejemplo)
            # print(f"📝 Documento insertado con ID: {result.inserted_id}")
            
            # Contar documentos en la colección
            count = collection.count_documents({})
            print(f"📊 Número de documentos en 'usuarios': {count}")
            
            # Buscar documentos (ejemplo)
            # usuarios = collection.find().limit(5)
            # print("👥 Primeros 5 usuarios:")
            # for usuario in usuarios:
            #     print(f"  - {usuario}")
            
        except Exception as e:
            print(f"❌ Error al trabajar con la colección: {e}")
    else:
        print("❌ No se pudo obtener la colección")


def ejemplo_singleton():
    """
    Ejemplo que demuestra el comportamiento singleton.
    """
    print("\n=== Ejemplo Singleton ===")
    
    # Crear múltiples "instancias"
    conn1 = MongoDBConnection()
    conn2 = MongoDBConnection()
    conn3 = get_database()
    
    # Verificar que todas son la misma instancia
    print(f"conn1 es conn2: {conn1 is conn2}")
    print(f"ID de conn1: {id(conn1)}")
    print(f"ID de conn2: {id(conn2)}")
    
    # Todas las instancias comparten el mismo estado
    if conn1.is_connected():
        print("🔗 Todas las instancias comparten la misma conexión")


def ejemplo_manejo_errores():
    """
    Ejemplo de manejo de errores y reconexión.
    """
    print("\n=== Ejemplo Manejo de Errores ===")
    
    mongo_conn = MongoDBConnection()
    
    # Intentar operación
    try:
        db = mongo_conn.get_database()
        if db:
            # Intentar una operación simple
            result = db.command("ping")
            print("✅ Ping exitoso:", result)
        else:
            print("❌ No se pudo obtener la base de datos")
            
    except Exception as e:
        print(f"❌ Error durante la operación: {e}")
        
        # Intentar reconectar
        print("🔄 Intentando reconectar...")
        if mongo_conn.connect():
            print("✅ Reconexión exitosa")
        else:
            print("❌ Reconexión falló")


def cerrar_conexiones():
    """
    Ejemplo de cómo cerrar las conexiones apropiadamente.
    """
    print("\n=== Cerrando Conexiones ===")
    
    mongo_conn = MongoDBConnection()
    mongo_conn.close_connection()
    print("🔒 Conexión cerrada")


if __name__ == "__main__":
    print("🚀 Iniciando ejemplos de MongoDB Connection Singleton\n")
    
    try:
        # Ejecutar ejemplos
        ejemplo_basico()
        ejemplo_con_coleccion()
        ejemplo_singleton()
        ejemplo_manejo_errores()
        
    except KeyboardInterrupt:
        print("\n⏹️ Ejecución interrumpida por el usuario")
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")
    finally:
        # Cerrar conexiones al finalizar
        cerrar_conexiones()
        print("\n✅ Ejemplos completados")