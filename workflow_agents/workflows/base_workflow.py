"""
Sistema de workflows para encadenar agentes IA con lógica condicional
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Union, Callable
from pydantic import BaseModel, Field
from enum import Enum
import json
import uuid
from datetime import datetime

from agents.base_agent import BaseAgent, AgentResponse

class StepType(str, Enum):
    """Tipos de pasos en un workflow"""
    AGENT = "agent"
    CONDITION = "condition"
    PARALLEL = "parallel"
    LOOP = "loop"

class StepStatus(str, Enum):
    """Estados de un paso en el workflow"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"

class WorkflowCondition(BaseModel):
    """Condición para evaluar en un workflow"""
    field_path: str = Field(..., description="Ruta al campo a evaluar (ej: 'response.metadata.is_calendar')")
    operator: str = Field(..., description="Operador de comparación (eq, ne, gt, lt, gte, lte, in, not_in)")
    value: Any = Field(..., description="Valor a comparar")
    description: str = Field(default="", description="Descripción de la condición")

class WorkflowStep(BaseModel):
    """Paso individual en un workflow"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="ID único del paso")
    name: str = Field(..., description="Nombre del paso")
    type: StepType = Field(..., description="Tipo de paso")
    agent_name: Optional[str] = Field(default=None, description="Nombre del agente a ejecutar")
    condition: Optional[WorkflowCondition] = Field(default=None, description="Condición para ejecutar este paso")
    next_step_id: Optional[str] = Field(default=None, description="ID del siguiente paso si la condición es true")
    else_step_id: Optional[str] = Field(default=None, description="ID del siguiente paso si la condición es false")
    parallel_steps: List[str] = Field(default_factory=list, description="IDs de pasos para ejecutar en paralelo")
    input_mapping: Dict[str, str] = Field(default_factory=dict, description="Mapeo de datos de entrada")
    output_mapping: Dict[str, str] = Field(default_factory=dict, description="Mapeo de datos de salida")
    
class StepExecution(BaseModel):
    """Resultado de la ejecución de un paso"""
    step_id: str = Field(..., description="ID del paso")
    status: StepStatus = Field(..., description="Estado de la ejecución")
    input_data: Any = Field(default=None, description="Datos de entrada")
    output_data: Any = Field(default=None, description="Datos de salida")
    agent_response: Optional[AgentResponse] = Field(default=None, description="Respuesta del agente")
    error_message: Optional[str] = Field(default=None, description="Mensaje de error")
    start_time: str = Field(default_factory=lambda: datetime.now().isoformat())
    end_time: Optional[str] = Field(default=None, description="Tiempo de finalización")
    execution_time_ms: Optional[float] = Field(default=None, description="Tiempo de ejecución en ms")

class WorkflowExecution(BaseModel):
    """Resultado completo de la ejecución de un workflow"""
    workflow_id: str = Field(..., description="ID del workflow")
    execution_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    status: StepStatus = Field(default=StepStatus.PENDING)
    steps_executed: List[StepExecution] = Field(default_factory=list)
    start_time: str = Field(default_factory=lambda: datetime.now().isoformat())
    end_time: Optional[str] = Field(default=None)
    total_execution_time_ms: Optional[float] = Field(default=None)
    final_output: Any = Field(default=None, description="Resultado final del workflow")
    context: Dict[str, Any] = Field(default_factory=dict, description="Contexto compartido entre pasos")

class BaseWorkflow(ABC):
    """Clase base para workflows"""
    
    def __init__(self, name: str, description: str = ""):
        self.name = name
        self.description = description
        self.id = str(uuid.uuid4())
        self.steps: Dict[str, WorkflowStep] = {}
        self.agents: Dict[str, BaseAgent] = {}
        self.start_step_id: Optional[str] = None
    
    def add_agent(self, name: str, agent: BaseAgent):
        """Agrega un agente al workflow"""
        self.agents[name] = agent
    
    def add_step(self, step: WorkflowStep) -> str:
        """Agrega un paso al workflow"""
        self.steps[step.id] = step
        return step.id
    
    def set_start_step(self, step_id: str):
        """Establece el paso inicial del workflow"""
        if step_id not in self.steps:
            raise ValueError(f"Step ID {step_id} no existe en el workflow")
        self.start_step_id = step_id
    
    def _evaluate_condition(self, condition: WorkflowCondition, context: Dict[str, Any]) -> bool:
        """Evalúa una condición basada en el contexto"""
        try:
            # Obtener el valor del campo usando la ruta
            field_value = self._get_field_value(condition.field_path, context)
            
            # Evaluar según el operador
            if condition.operator == "eq":
                return field_value == condition.value
            elif condition.operator == "ne":
                return field_value != condition.value
            elif condition.operator == "gt":
                return field_value > condition.value
            elif condition.operator == "lt":
                return field_value < condition.value
            elif condition.operator == "gte":
                return field_value >= condition.value
            elif condition.operator == "lte":
                return field_value <= condition.value
            elif condition.operator == "in":
                return field_value in condition.value
            elif condition.operator == "not_in":
                return field_value not in condition.value
            else:
                raise ValueError(f"Operador no soportado: {condition.operator}")
                
        except Exception as e:
            print(f"Error evaluando condición: {e}")
            return False
    
    def _get_field_value(self, field_path: str, context: Dict[str, Any]) -> Any:
        """Obtiene un valor del contexto usando una ruta de campo"""
        parts = field_path.split('.')
        current = context
        
        for part in parts:
            if isinstance(current, dict):
                current = current.get(part)
            elif hasattr(current, part):
                current = getattr(current, part)
            else:
                raise ValueError(f"Campo {part} no encontrado en la ruta {field_path}")
        
        return current
    
    def _apply_input_mapping(self, mapping: Dict[str, str], context: Dict[str, Any]) -> str:
        """Aplica el mapeo de entrada para obtener los datos del agente"""
        if not mapping:
            return context.get('input_data', '')
        
        # Por simplicidad, tomamos el primer mapeo
        source_field = list(mapping.values())[0] if mapping else 'input_data'
        return self._get_field_value(source_field, context)
    
    def _apply_output_mapping(self, mapping: Dict[str, str], agent_response: AgentResponse, context: Dict[str, Any]):
        """Aplica el mapeo de salida para guardar los resultados en el contexto"""
        if not mapping:
            # Mapeo por defecto
            context['last_response'] = agent_response.model_dump()
            return
        
        for target_field, source_field in mapping.items():
            try:
                value = self._get_field_value(source_field, {'response': agent_response.model_dump()})
                # Guardar en el contexto usando el target_field
                self._set_field_value(target_field, value, context)
            except Exception as e:
                print(f"Error aplicando mapeo de salida: {e}")
    
    def _set_field_value(self, field_path: str, value: Any, context: Dict[str, Any]):
        """Establece un valor en el contexto usando una ruta de campo"""
        parts = field_path.split('.')
        current = context
        
        for part in parts[:-1]:
            if part not in current:
                current[part] = {}
            current = current[part]
        
        current[parts[-1]] = value
    
    async def execute(self, input_data: str, initial_context: Dict[str, Any] = None) -> WorkflowExecution:
        """Ejecuta el workflow"""
        if not self.start_step_id:
            raise ValueError("No se ha establecido un paso inicial para el workflow")
        
        execution = WorkflowExecution(
            workflow_id=self.id,
            context=initial_context or {}
        )
        execution.context['input_data'] = input_data
        execution.status = StepStatus.RUNNING
        
        start_time = datetime.now()
        
        try:
            current_step_id = self.start_step_id
            
            while current_step_id:
                step = self.steps.get(current_step_id)
                if not step:
                    break
                
                step_execution = await self._execute_step(step, execution.context)
                execution.steps_executed.append(step_execution)
                
                if step_execution.status == StepStatus.FAILED:
                    execution.status = StepStatus.FAILED
                    break
                
                # Determinar el siguiente paso
                current_step_id = self._get_next_step_id(step, step_execution, execution.context)
            
            if execution.status != StepStatus.FAILED:
                execution.status = StepStatus.COMPLETED
                execution.final_output = execution.context.get('final_output', execution.context.get('last_response'))
            
        except Exception as e:
            execution.status = StepStatus.FAILED
            # Agregar paso de error si no hay pasos ejecutados
            if not execution.steps_executed:
                error_step = StepExecution(
                    step_id="error",
                    status=StepStatus.FAILED,
                    error_message=str(e)
                )
                execution.steps_executed.append(error_step)
        
        end_time = datetime.now()
        execution.end_time = end_time.isoformat()
        execution.total_execution_time_ms = (end_time - start_time).total_seconds() * 1000
        
        return execution
    
    async def _execute_step(self, step: WorkflowStep, context: Dict[str, Any]) -> StepExecution:
        """Ejecuta un paso individual"""
        step_execution = StepExecution(
            step_id=step.id,
            status=StepStatus.RUNNING
        )
        
        start_time = datetime.now()
        
        try:
            if step.type == StepType.AGENT:
                # Ejecutar agente
                agent = self.agents.get(step.agent_name)
                if not agent:
                    raise ValueError(f"Agente {step.agent_name} no encontrado")
                
                # Aplicar mapeo de entrada
                input_data = self._apply_input_mapping(step.input_mapping, context)
                step_execution.input_data = input_data
                
                # Ejecutar agente
                agent_response = await agent.process(input_data, context)
                step_execution.agent_response = agent_response
                step_execution.output_data = agent_response.model_dump()
                
                # Aplicar mapeo de salida
                self._apply_output_mapping(step.output_mapping, agent_response, context)
                
                if agent_response.success:
                    step_execution.status = StepStatus.COMPLETED
                else:
                    step_execution.status = StepStatus.FAILED
                    step_execution.error_message = agent_response.error_message
            
            elif step.type == StepType.CONDITION:
                # Evaluar condición (este tipo de paso no ejecuta agentes, solo evalúa)
                step_execution.status = StepStatus.COMPLETED
                step_execution.output_data = {"condition_evaluated": True}
            
            else:
                raise ValueError(f"Tipo de paso no soportado: {step.type}")
                
        except Exception as e:
            step_execution.status = StepStatus.FAILED
            step_execution.error_message = str(e)
        
        end_time = datetime.now()
        step_execution.end_time = end_time.isoformat()
        step_execution.execution_time_ms = (end_time - start_time).total_seconds() * 1000
        
        return step_execution
    
    def _get_next_step_id(self, step: WorkflowStep, step_execution: StepExecution, context: Dict[str, Any]) -> Optional[str]:
        """Determina el ID del siguiente paso basado en condiciones"""
        if step_execution.status == StepStatus.FAILED:
            return None
        
        # Si el paso tiene una condición, evaluarla
        if step.condition:
            condition_result = self._evaluate_condition(step.condition, context)
            if condition_result and step.next_step_id:
                return step.next_step_id
            elif not condition_result and step.else_step_id:
                return step.else_step_id
            else:
                return None
        
        # Si no hay condición, continuar al siguiente paso
        return step.next_step_id
    
    def get_step_summary(self) -> List[Dict[str, Any]]:
        """Retorna un resumen de todos los pasos del workflow"""
        summary = []
        for step in self.steps.values():
            summary.append({
                "id": step.id,
                "name": step.name,
                "type": step.type,
                "agent_name": step.agent_name,
                "has_condition": step.condition is not None,
                "next_step": step.next_step_id,
                "else_step": step.else_step_id
            })
        return summary
    
    def __str__(self) -> str:
        return f"Workflow(name='{self.name}', steps={len(self.steps)}, agents={len(self.agents)})"
    
    def __repr__(self) -> str:
        return self.__str__()