"""
Orquestador principal del sistema de workflows de agentes.

Este módulo contiene la clase WorkflowOrchestrator que se encarga de
coordinar la ejecución de workflows basados en configuraciones JSON.
"""

import json
import logging
from typing import Any, Dict, List, Optional
from pathlib import Path

from core.base_classes import BaseAgent, WorkflowStep


class WorkflowOrchestrator:
    """
    Orquestador principal para la ejecución de workflows de agentes.
    
    Esta clase se encarga de:
    - Cargar configuraciones de workflow desde archivos JSON
    - Mantener un registro de agentes disponibles
    - Ejecutar secuencias de agentes con encadenamiento de datos
    - Manejar errores y logging durante la ejecución
    """
    
    def __init__(self, config_path: str):
        """
        Inicializa el orquestador con la ruta al archivo de configuración.
        
        Args:
            config_path: Ruta al archivo JSON de configuración del workflow
        """
        self.config_path = Path(config_path)
        self.config = {}
        self.agents: Dict[str, BaseAgent] = {}
        self.workflow_steps: List[WorkflowStep] = []
        
        # Configurar logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)
        
        # Cargar configuración al inicializar
        self._load_config()
    
    def _load_config(self) -> None:
        """
        Carga la configuración del workflow desde el archivo JSON.
        
        Raises:
            FileNotFoundError: Si el archivo de configuración no existe
            json.JSONDecodeError: Si el archivo JSON es inválido
        """
        try:
            with open(self.config_path, 'r', encoding='utf-8') as file:
                self.config = json.load(file)
            
            self.logger.info(f"Configuración cargada desde: {self.config_path}")
            self._parse_workflow_steps()
            
        except FileNotFoundError:
            self.logger.error(f"Archivo de configuración no encontrado: {self.config_path}")
            raise
        except json.JSONDecodeError as e:
            self.logger.error(f"Error al parsear JSON: {e}")
            raise
    
    def _parse_workflow_steps(self) -> None:
        """
        Parsea los pasos del workflow desde la configuración cargada.
        """
        workflow = self.config.get('workflow', [])
        self.workflow_steps = []
        
        for step_config in workflow:
            step = WorkflowStep(
                agent_name=step_config['agent'],
                task=step_config.get('task'),
                params=step_config.get('params', {})
            )
            self.workflow_steps.append(step)
        
        self.logger.info(f"Workflow parseado con {len(self.workflow_steps)} pasos")
    
    def register_agent(self, agent: BaseAgent) -> None:
        """
        Registra un agente en el orquestador.
        
        Args:
            agent: Instancia del agente a registrar
        """
        self.agents[agent.name] = agent
        self.logger.info(f"Agente registrado: {agent.name}")
    
    def get_agent(self, name: str) -> Optional[BaseAgent]:
        """
        Obtiene un agente registrado por su nombre.
        
        Args:
            name: Nombre del agente
            
        Returns:
            BaseAgent: Instancia del agente o None si no existe
        """
        return self.agents.get(name)
    
    def run_workflow(self, initial_data: Any = None) -> Any:
        """
        Ejecuta el workflow completo con encadenamiento de datos.
        
        Args:
            initial_data: Datos iniciales para el primer agente
            
        Returns:
            Any: Resultado final del último agente en el workflow
            
        Raises:
            ValueError: Si un agente requerido no está registrado
            Exception: Si ocurre un error durante la ejecución
        """
        if not self.workflow_steps:
            self.logger.warning("No hay pasos definidos en el workflow")
            return initial_data
        
        self.logger.info("Iniciando ejecución del workflow")
        current_data = initial_data
        
        try:
            for i, step in enumerate(self.workflow_steps):
                self.logger.info(f"Ejecutando paso {i+1}/{len(self.workflow_steps)}: {step.agent_name}")
                
                # Verificar que el agente existe
                agent = self.get_agent(step.agent_name)
                if not agent:
                    raise ValueError(f"Agente '{step.agent_name}' no está registrado")
                
                # Ejecutar el agente
                try:
                    current_data = agent.execute(current_data, step.task)
                    self.logger.info(f"Paso {i+1} completado exitosamente")
                    
                except Exception as e:
                    self.logger.error(f"Error en el paso {i+1} ({step.agent_name}): {str(e)}")
                    raise
            
            self.logger.info("Workflow completado exitosamente")
            return current_data
            
        except Exception as e:
            self.logger.error(f"Error durante la ejecución del workflow: {str(e)}")
            raise
    
    def reload_config(self) -> None:
        """
        Recarga la configuración del workflow desde el archivo.
        """
        self.logger.info("Recargando configuración del workflow")
        self._load_config()
    
    def get_workflow_info(self) -> Dict[str, Any]:
        """
        Obtiene información sobre el workflow actual.
        
        Returns:
            Dict: Información del workflow incluyendo pasos y agentes registrados
        """
        return {
            'config_path': str(self.config_path),
            'workflow_name': self.config.get('name', 'Sin nombre'),
            'description': self.config.get('description', 'Sin descripción'),
            'steps_count': len(self.workflow_steps),
            'registered_agents': list(self.agents.keys()),
            'workflow_steps': [
                {
                    'agent': step.agent_name,
                    'task': step.task,
                    'params': step.params
                }
                for step in self.workflow_steps
            ]
        }