"""
Agente extractor de datos para el sistema de workflows.

Este módulo implementa un agente que se especializa en extraer información
de diversas fuentes de datos usando los conectores disponibles.
"""

import logging
from typing import Any, Dict, List, Optional

from core.base_classes import BaseAgent, BaseConnector


class DataExtractorAgent(BaseAgent):
    """
    Agente especializado en la extracción de datos desde múltiples fuentes.
    
    Este agente puede conectarse a diferentes fuentes de datos a través
    de conectores y extraer información específica basada en tareas definidas.
    """
    
    def __init__(self, name: str = "DataExtractor", config: Optional[Dict[str, Any]] = None):
        """
        Inicializa el agente extractor de datos.
        
        Args:
            name: Nombre identificador del agente
            config: Configuración específica del agente
        """
        super().__init__(name, config or {})
        self.logger = logging.getLogger(__name__)
        self.extracted_data = {}
    
    def execute(self, data: Any, task: Optional[str] = None) -> Any:
        """
        Ejecuta una tarea de extracción de datos.
        
        Args:
            data: Datos de entrada (puede incluir parámetros de consulta)
            task: Tarea específica a realizar
            
        Returns:
            Any: Datos extraídos según la tarea especificada
            
        Raises:
            ValueError: Si la tarea no es reconocida
            ConnectionError: Si no se puede establecer conexión con la fuente de datos
        """
        self.logger.info(f"Ejecutando tarea de extracción: {task}")
        
        # Determinar qué tarea ejecutar
        if task == "get_user_info":
            return self._get_user_info(data)
        elif task == "get_orders_by_user":
            return self._get_orders_by_user(data)
        elif task == "extract_all_users":
            return self._extract_all_users(data)
        elif task == "extract_summary":
            return self._extract_summary(data)
        else:
            # Tarea por defecto si no se especifica
            return self._default_extraction(data)
    
    def _get_user_info(self, data: Any) -> Dict[str, Any]:
        """
        Extrae información específica de un usuario.
        
        Args:
            data: Debe contener 'user_id' para identificar el usuario
            
        Returns:
            Dict: Información del usuario extraída
        """
        try:
            # Obtener parámetros de entrada
            if isinstance(data, dict):
                user_id = data.get('user_id')
            else:
                user_id = data
            
            if not user_id:
                self.logger.warning("No se proporcionó user_id, extrayendo primer usuario")
                user_id = 1
            
            # Usar conector SQL si está disponible
            sql_connector = self.get_connector('sql')
            if sql_connector:
                if not sql_connector.connection:
                    sql_connector.connect()
                
                query = "SELECT * FROM users WHERE id = %(user_id)s"
                params = {'user_id': user_id}
                
                users = sql_connector.execute(query, params)
                
                if users:
                    user_info = users[0]
                    self.logger.info(f"Usuario extraído: {user_info['name']}")
                    return {
                        'status': 'success',
                        'user_id': user_info['id'],
                        'user_name': user_info['name'],
                        'user_email': user_info['email'],
                        'user_age': user_info['age'],
                        'extraction_source': 'sql_database'
                    }
                else:
                    self.logger.warning(f"Usuario con ID {user_id} no encontrado")
                    return {
                        'status': 'not_found',
                        'user_id': user_id,
                        'message': f'Usuario con ID {user_id} no encontrado'
                    }
            else:
                # Fallback: datos simulados sin conector
                return self._simulate_user_extraction(user_id)
                
        except Exception as e:
            self.logger.error(f"Error extrayendo información de usuario: {str(e)}")
            return {
                'status': 'error',
                'message': str(e),
                'user_id': user_id if 'user_id' in locals() else None
            }
    
    def _get_orders_by_user(self, data: Any) -> Dict[str, Any]:
        """
        Extrae las órdenes de un usuario específico.
        """
        try:
            user_id = data.get('user_id') if isinstance(data, dict) else data
            
            sql_connector = self.get_connector('sql')
            if sql_connector:
                if not sql_connector.connection:
                    sql_connector.connect()
                
                query = "SELECT * FROM orders WHERE user_id = %(user_id)s"
                params = {'user_id': user_id}
                
                orders = sql_connector.execute(query, params)
                
                return {
                    'status': 'success',
                    'user_id': user_id,
                    'orders_count': len(orders),
                    'orders': orders,
                    'total_amount': sum(order['amount'] for order in orders)
                }
            else:
                return {'status': 'error', 'message': 'No hay conector SQL disponible'}
                
        except Exception as e:
            self.logger.error(f"Error extrayendo órdenes: {str(e)}")
            return {'status': 'error', 'message': str(e)}
    
    def _extract_all_users(self, data: Any) -> Dict[str, Any]:
        """
        Extrae información de todos los usuarios.
        """
        try:
            sql_connector = self.get_connector('sql')
            if sql_connector:
                if not sql_connector.connection:
                    sql_connector.connect()
                
                query = "SELECT * FROM users"
                users = sql_connector.execute(query)
                
                return {
                    'status': 'success',
                    'users_count': len(users),
                    'users': users,
                    'extraction_timestamp': self._get_timestamp()
                }
            else:
                return {'status': 'error', 'message': 'No hay conector SQL disponible'}
                
        except Exception as e:
            self.logger.error(f"Error extrayendo todos los usuarios: {str(e)}")
            return {'status': 'error', 'message': str(e)}
    
    def _extract_summary(self, data: Any) -> Dict[str, Any]:
        """
        Extrae un resumen general de los datos.
        """
        try:
            sql_connector = self.get_connector('sql')
            if sql_connector:
                if not sql_connector.connection:
                    sql_connector.connect()
                
                # Obtener conteos básicos
                users = sql_connector.execute("SELECT * FROM users")
                orders = sql_connector.execute("SELECT * FROM orders")
                
                return {
                    'status': 'success',
                    'summary': {
                        'total_users': len(users),
                        'total_orders': len(orders),
                        'average_age': sum(user['age'] for user in users) / len(users) if users else 0,
                        'total_revenue': sum(order['amount'] for order in orders)
                    },
                    'extraction_type': 'summary',
                    'extraction_timestamp': self._get_timestamp()
                }
            else:
                return {'status': 'error', 'message': 'No hay conector SQL disponible'}
                
        except Exception as e:
            self.logger.error(f"Error extrayendo resumen: {str(e)}")
            return {'status': 'error', 'message': str(e)}
    
    def _default_extraction(self, data: Any) -> Dict[str, Any]:
        """
        Extracción por defecto cuando no se especifica tarea.
        """
        self.logger.info("Ejecutando extracción por defecto")
        return {
            'status': 'success',
            'message': 'Extracción por defecto ejecutada',
            'input_data': data,
            'agent_name': self.name,
            'timestamp': self._get_timestamp()
        }
    
    def _simulate_user_extraction(self, user_id: Any) -> Dict[str, Any]:
        """
        Simula extracción de usuario cuando no hay conector disponible.
        """
        simulated_users = {
            1: {'name': 'Juan Pérez', 'email': 'juan@email.com', 'age': 30},
            2: {'name': 'María García', 'email': 'maria@email.com', 'age': 25},
            3: {'name': 'Carlos López', 'email': 'carlos@email.com', 'age': 35}
        }
        
        user_info = simulated_users.get(user_id, {
            'name': 'Usuario Desconocido',
            'email': 'unknown@email.com',
            'age': 0
        })
        
        return {
            'status': 'success',
            'user_id': user_id,
            'user_name': user_info['name'],
            'user_email': user_info['email'],
            'user_age': user_info['age'],
            'extraction_source': 'simulated_data'
        }
    
    def _get_timestamp(self) -> str:
        """
        Obtiene timestamp actual en formato ISO.
        """
        from datetime import datetime
        return datetime.now().isoformat()
    
    def get_extraction_history(self) -> List[Dict[str, Any]]:
        """
        Retorna el historial de extracciones realizadas.
        """
        return list(self.extracted_data.values())
    
    def clear_extraction_history(self) -> None:
        """
        Limpia el historial de extracciones.
        """
        self.extracted_data.clear()
        self.logger.info("Historial de extracciones limpiado")