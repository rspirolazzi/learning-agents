"""
Workflow simple para casos de uso comunes
"""

from typing import Dict, Any, Optional
from workflows.base_workflow import BaseWorkflow, WorkflowStep, WorkflowCondition, StepType
from agents.base_agent import BaseAgent

class SimpleWorkflow(BaseWorkflow):
    """Workflow simplificado para casos de uso comunes"""
    
    def __init__(self, name: str, description: str = ""):
        super().__init__(name, description)
        self._step_counter = 0
    
    def _generate_step_name(self, prefix: str = "step") -> str:
        """Genera un nombre único para un paso"""
        self._step_counter += 1
        return f"{prefix}_{self._step_counter}"
    
    def add_agent_step(self, 
                      agent_name: str, 
                      agent: BaseAgent,
                      step_name: Optional[str] = None,
                      input_mapping: Dict[str, str] = None,
                      output_mapping: Dict[str, str] = None) -> str:
        """
        Agrega un paso de agente al workflow
        
        Args:
            agent_name: Nombre del agente
            agent: Instancia del agente
            step_name: Nombre del paso (opcional)
            input_mapping: Mapeo de datos de entrada
            output_mapping: Mapeo de datos de salida
            
        Returns:
            str: ID del paso creado
        """
        if step_name is None:
            step_name = self._generate_step_name(f"agent_{agent_name}")
        
        # Agregar el agente al workflow
        self.add_agent(agent_name, agent)
        
        # Crear el paso
        step = WorkflowStep(
            name=step_name,
            type=StepType.AGENT,
            agent_name=agent_name,
            input_mapping=input_mapping or {},
            output_mapping=output_mapping or {}
        )
        
        return self.add_step(step)
    
    def add_conditional_step(self,
                           agent_name: str,
                           agent: BaseAgent,
                           condition_field: str,
                           condition_operator: str,
                           condition_value: Any,
                           step_name: Optional[str] = None,
                           condition_description: str = "",
                           input_mapping: Dict[str, str] = None,
                           output_mapping: Dict[str, str] = None) -> str:
        """
        Agrega un paso condicional al workflow
        
        Args:
            agent_name: Nombre del agente
            agent: Instancia del agente
            condition_field: Campo a evaluar en la condición
            condition_operator: Operador de la condición (eq, ne, etc.)
            condition_value: Valor a comparar
            step_name: Nombre del paso (opcional)
            condition_description: Descripción de la condición
            input_mapping: Mapeo de datos de entrada
            output_mapping: Mapeo de datos de salida
            
        Returns:
            str: ID del paso creado
        """
        if step_name is None:
            step_name = self._generate_step_name(f"conditional_{agent_name}")
        
        # Agregar el agente al workflow
        self.add_agent(agent_name, agent)
        
        # Crear la condición
        condition = WorkflowCondition(
            field_path=condition_field,
            operator=condition_operator,
            value=condition_value,
            description=condition_description
        )
        
        # Crear el paso
        step = WorkflowStep(
            name=step_name,
            type=StepType.AGENT,
            agent_name=agent_name,
            condition=condition,
            input_mapping=input_mapping or {},
            output_mapping=output_mapping or {}
        )
        
        return self.add_step(step)
    
    def connect_steps(self, from_step_id: str, to_step_id: str, condition_result: bool = True):
        """
        Conecta dos pasos en el workflow
        
        Args:
            from_step_id: ID del paso origen
            to_step_id: ID del paso destino
            condition_result: Si True, conecta cuando la condición es verdadera;
                            si False, conecta cuando es falsa
        """
        if from_step_id not in self.steps:
            raise ValueError(f"Paso origen {from_step_id} no existe")
        if to_step_id not in self.steps:
            raise ValueError(f"Paso destino {to_step_id} no existe")
        
        step = self.steps[from_step_id]
        if condition_result:
            step.next_step_id = to_step_id
        else:
            step.else_step_id = to_step_id
    
    def create_linear_workflow(self, agents_config: list) -> str:
        """
        Crea un workflow lineal simple
        
        Args:
            agents_config: Lista de configuraciones de agentes
                          Cada elemento debe ser un dict con 'name', 'agent', y opcionalmente 'condition'
                          
        Returns:
            str: ID del primer paso
        """
        if not agents_config:
            raise ValueError("Se requiere al menos un agente")
        
        previous_step_id = None
        first_step_id = None
        
        for i, config in enumerate(agents_config):
            agent_name = config['name']
            agent = config['agent']
            condition_config = config.get('condition')
            
            if condition_config:
                # Crear paso condicional
                step_id = self.add_conditional_step(
                    agent_name=agent_name,
                    agent=agent,
                    condition_field=condition_config['field'],
                    condition_operator=condition_config['operator'],
                    condition_value=condition_config['value'],
                    condition_description=condition_config.get('description', ''),
                    input_mapping=config.get('input_mapping'),
                    output_mapping=config.get('output_mapping')
                )
            else:
                # Crear paso normal
                step_id = self.add_agent_step(
                    agent_name=agent_name,
                    agent=agent,
                    input_mapping=config.get('input_mapping'),
                    output_mapping=config.get('output_mapping')
                )
            
            if i == 0:
                first_step_id = step_id
                self.set_start_step(step_id)
            
            # Conectar con el paso anterior
            if previous_step_id:
                self.connect_steps(previous_step_id, step_id)
            
            previous_step_id = step_id
        
        return first_step_id
    
    def create_conditional_branch_workflow(self, 
                                         validator_config: dict, 
                                         processor_config: dict,
                                         failure_step_config: dict = None) -> str:
        """
        Crea un workflow con ramificación condicional (perfecto para tu caso de uso)
        
        Args:
            validator_config: Configuración del agente validador
            processor_config: Configuración del agente procesador  
            failure_step_config: Configuración opcional para cuando falla la validación
            
        Returns:
            str: ID del primer paso
        """
        # Crear paso validador
        validator_step_id = self.add_conditional_step(
            agent_name=validator_config['name'],
            agent=validator_config['agent'],
            condition_field=validator_config['condition']['field'],
            condition_operator=validator_config['condition']['operator'],
            condition_value=validator_config['condition']['value'],
            condition_description=validator_config['condition'].get('description', ''),
            input_mapping=validator_config.get('input_mapping'),
            output_mapping=validator_config.get('output_mapping')
        )
        
        # Crear paso procesador
        processor_step_id = self.add_agent_step(
            agent_name=processor_config['name'],
            agent=processor_config['agent'],
            input_mapping=processor_config.get('input_mapping'),
            output_mapping=processor_config.get('output_mapping')
        )
        
        # Conectar validador -> procesador (cuando condición es true)
        self.connect_steps(validator_step_id, processor_step_id, condition_result=True)
        
        # Si hay configuración de fallo, crear ese paso
        if failure_step_config:
            failure_step_id = self.add_agent_step(
                agent_name=failure_step_config['name'],
                agent=failure_step_config['agent'],
                input_mapping=failure_step_config.get('input_mapping'),
                output_mapping=failure_step_config.get('output_mapping')
            )
            # Conectar validador -> fallo (cuando condición es false)
            self.connect_steps(validator_step_id, failure_step_id, condition_result=False)
        
        # Establecer paso inicial
        self.set_start_step(validator_step_id)
        
        return validator_step_id