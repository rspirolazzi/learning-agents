"""
Agente transformador de datos para el sistema de workflows.

Este módulo implementa un agente que se especializa en transformar y formatear
datos recibidos de otros agentes en el workflow.
"""

import logging
from typing import Any, Dict, List, Optional
from datetime import datetime

from core.base_classes import BaseAgent


class DataTransformerAgent(BaseAgent):
    """
    Agente especializado en la transformación y formateo de datos.
    
    Este agente toma datos de entrada y los transforma según diferentes
    formatos y estructuras para cumplir con requisitos específicos.
    """
    
    def __init__(self, name: str = "DataTransformer", config: Optional[Dict[str, Any]] = None):
        """
        Inicializa el agente transformador de datos.
        
        Args:
            name: Nombre identificador del agente
            config: Configuración específica del agente
        """
        super().__init__(name, config or {})
        self.logger = logging.getLogger(__name__)
        self.transformation_history = []
    
    def execute(self, data: Any, task: Optional[str] = None) -> Any:
        """
        Ejecuta una tarea de transformación de datos.
        
        Args:
            data: Datos de entrada a transformar
            task: Tarea específica a realizar
            
        Returns:
            Any: Datos transformados según la tarea especificada
        """
        self.logger.info(f"Ejecutando transformación: {task}")
        
        # Determinar qué transformación ejecutar
        if task == "format_report":
            return self._format_report(data)
        elif task == "format_user_summary":
            return self._format_user_summary(data)
        elif task == "json_to_csv":
            return self._json_to_csv(data)
        elif task == "normalize_data":
            return self._normalize_data(data)
        elif task == "aggregate_data":
            return self._aggregate_data(data)
        else:
            # Transformación por defecto
            return self._default_transformation(data)
    
    def _format_report(self, data: Any) -> Dict[str, Any]:
        """
        Formatea los datos en un reporte estructurado.
        
        Args:
            data: Datos a formatear (generalmente del DataExtractorAgent)
            
        Returns:
            Dict: Reporte formateado
        """
        try:
            if not isinstance(data, dict):
                self.logger.warning("Datos de entrada no son un diccionario, convirtiendo")
                data = {'raw_data': data}
            
            # Crear estructura del reporte
            report = {
                'report_header': {
                    'title': 'Reporte de Datos de Usuario',
                    'generated_at': datetime.now().isoformat(),
                    'generated_by': self.name,
                    'report_id': f"RPT_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                },
                'data_section': {},
                'summary': {},
                'metadata': {
                    'source_agent': 'DataExtractor',
                    'transformation_type': 'format_report',
                    'status': 'success'
                }
            }
            
            # Procesar diferentes tipos de datos extraídos
            if data.get('status') == 'success' and 'user_name' in data:
                # Datos de usuario individual
                report['data_section'] = {
                    'user_information': {
                        'id': data.get('user_id'),
                        'name': data.get('user_name'),
                        'email': data.get('user_email'),
                        'age': data.get('user_age'),
                        'source': data.get('extraction_source', 'unknown')
                    }
                }
                
                report['summary'] = {
                    'record_type': 'individual_user',
                    'records_processed': 1,
                    'data_quality': 'complete' if all([
                        data.get('user_name'),
                        data.get('user_email'),
                        data.get('user_age')
                    ]) else 'incomplete'
                }
                
            elif 'users' in data:
                # Datos de múltiples usuarios
                users = data['users']
                report['data_section'] = {
                    'user_list': users,
                    'user_count': len(users)
                }
                
                report['summary'] = {
                    'record_type': 'user_list',
                    'records_processed': len(users),
                    'average_age': sum(user.get('age', 0) for user in users) / len(users) if users else 0,
                    'data_quality': 'complete'
                }
                
            elif 'summary' in data:
                # Datos de resumen
                report['data_section'] = data['summary']
                report['summary'] = {
                    'record_type': 'summary_data',
                    'total_users': data['summary'].get('total_users', 0),
                    'total_orders': data['summary'].get('total_orders', 0),
                    'total_revenue': data['summary'].get('total_revenue', 0)
                }
                
            else:
                # Datos genéricos
                report['data_section'] = {
                    'raw_data': data
                }
                report['summary'] = {
                    'record_type': 'generic_data',
                    'data_keys': list(data.keys()) if isinstance(data, dict) else []
                }
            
            # Registrar transformación
            self._log_transformation('format_report', data, report)
            
            self.logger.info("Reporte formateado exitosamente")
            return report
            
        except Exception as e:
            self.logger.error(f"Error formateando reporte: {str(e)}")
            return {
                'report_header': {
                    'title': 'Reporte de Error',
                    'generated_at': datetime.now().isoformat(),
                    'generated_by': self.name
                },
                'error': {
                    'message': str(e),
                    'input_data': str(data)[:500]  # Limitar tamaño para logging
                },
                'metadata': {
                    'transformation_type': 'format_report',
                    'status': 'error'
                }
            }
    
    def _format_user_summary(self, data: Any) -> Dict[str, Any]:
        """
        Crea un resumen conciso de información de usuario.
        """
        try:
            if isinstance(data, dict) and data.get('user_name'):
                return {
                    'user_summary': {
                        'display_name': data.get('user_name'),
                        'contact': data.get('user_email'),
                        'demographic': f"{data.get('user_age', 'N/A')} años",
                        'id_reference': data.get('user_id')
                    },
                    'formatted_at': datetime.now().isoformat(),
                    'format_type': 'user_summary'
                }
            else:
                return {
                    'error': 'Datos de usuario no válidos para resumen',
                    'received_data': str(data)[:200]
                }
                
        except Exception as e:
            return {'error': f'Error en formato de resumen: {str(e)}'}
    
    def _json_to_csv(self, data: Any) -> Dict[str, Any]:
        """
        Convierte datos JSON a formato CSV (simulado como string).
        """
        try:
            if isinstance(data, dict) and 'users' in data:
                users = data['users']
                
                # Crear headers CSV
                if users:
                    headers = list(users[0].keys())
                    csv_content = ','.join(headers) + '\n'
                    
                    # Agregar filas
                    for user in users:
                        row = ','.join(str(user.get(header, '')) for header in headers)
                        csv_content += row + '\n'
                    
                    return {
                        'csv_content': csv_content,
                        'format': 'csv',
                        'rows_count': len(users),
                        'columns': headers
                    }
            
            return {'error': 'Datos no compatibles con formato CSV'}
            
        except Exception as e:
            return {'error': f'Error en conversión CSV: {str(e)}'}
    
    def _normalize_data(self, data: Any) -> Dict[str, Any]:
        """
        Normaliza los datos a un formato estándar.
        """
        try:
            normalized = {
                'normalized_data': {},
                'normalization_rules': [],
                'original_structure': type(data).__name__
            }
            
            if isinstance(data, dict):
                # Normalizar keys a snake_case y values a tipos estándar
                for key, value in data.items():
                    normalized_key = key.lower().replace(' ', '_').replace('-', '_')
                    
                    if isinstance(value, str):
                        normalized_value = value.strip()
                    elif isinstance(value, (int, float)):
                        normalized_value = value
                    else:
                        normalized_value = str(value)
                    
                    normalized['normalized_data'][normalized_key] = normalized_value
                    normalized['normalization_rules'].append(f"{key} -> {normalized_key}")
            
            return normalized
            
        except Exception as e:
            return {'error': f'Error en normalización: {str(e)}'}
    
    def _aggregate_data(self, data: Any) -> Dict[str, Any]:
        """
        Agrega y resume datos múltiples.
        """
        try:
            if isinstance(data, dict) and 'users' in data:
                users = data['users']
                
                aggregation = {
                    'total_records': len(users),
                    'age_statistics': {
                        'min_age': min(user.get('age', 0) for user in users) if users else 0,
                        'max_age': max(user.get('age', 0) for user in users) if users else 0,
                        'avg_age': sum(user.get('age', 0) for user in users) / len(users) if users else 0
                    },
                    'email_domains': self._extract_email_domains(users),
                    'aggregated_at': datetime.now().isoformat()
                }
                
                return aggregation
            
            return {'error': 'Datos no aptos para agregación'}
            
        except Exception as e:
            return {'error': f'Error en agregación: {str(e)}'}
    
    def _extract_email_domains(self, users: List[Dict[str, Any]]) -> Dict[str, int]:
        """
        Extrae y cuenta dominios de email de una lista de usuarios.
        """
        domains = {}
        for user in users:
            email = user.get('email', '')
            if '@' in email:
                domain = email.split('@')[1]
                domains[domain] = domains.get(domain, 0) + 1
        return domains
    
    def _default_transformation(self, data: Any) -> Dict[str, Any]:
        """
        Transformación por defecto cuando no se especifica tarea.
        """
        return {
            'transformed_data': data,
            'transformation_type': 'default_passthrough',
            'transformed_at': datetime.now().isoformat(),
            'agent_name': self.name,
            'original_type': type(data).__name__
        }
    
    def _log_transformation(self, transformation_type: str, input_data: Any, output_data: Any) -> None:
        """
        Registra la transformación en el historial.
        """
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'transformation_type': transformation_type,
            'input_size': len(str(input_data)),
            'output_size': len(str(output_data)),
            'success': 'error' not in output_data
        }
        
        self.transformation_history.append(log_entry)
        
        # Mantener solo las últimas 100 transformaciones
        if len(self.transformation_history) > 100:
            self.transformation_history = self.transformation_history[-100:]
    
    def get_transformation_stats(self) -> Dict[str, Any]:
        """
        Obtiene estadísticas de las transformaciones realizadas.
        """
        if not self.transformation_history:
            return {'message': 'No hay transformaciones registradas'}
        
        successful = sum(1 for t in self.transformation_history if t['success'])
        failed = len(self.transformation_history) - successful
        
        transformation_types = {}
        for t in self.transformation_history:
            t_type = t['transformation_type']
            transformation_types[t_type] = transformation_types.get(t_type, 0) + 1
        
        return {
            'total_transformations': len(self.transformation_history),
            'successful': successful,
            'failed': failed,
            'success_rate': (successful / len(self.transformation_history)) * 100,
            'transformation_types': transformation_types,
            'last_transformation': self.transformation_history[-1]['timestamp']
        }