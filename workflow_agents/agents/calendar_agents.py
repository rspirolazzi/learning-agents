"""
Agentes especializados para el manejo de eventos de calendario
"""

from typing import Dict, Any
from pydantic import BaseModel, Field
import json
from agents.base_agent import BaseAgent, AgentResponse
from client_openia import client, model

class CalendarValidationResult(BaseModel):
    """Resultado de la validación de evento de calendario"""
    is_calendar_event: bool = Field(..., description="Indica si es un evento de calendario")
    confidence_score: float = Field(..., description="Puntuación de confianza entre 0 y 1")
    reasoning: str = Field(..., description="Explicación del razonamiento")

class CalendarEventDetails(BaseModel):
    """Detalles extraídos de un evento de calendario"""
    event_name: str = Field(..., description="Nombre del evento")
    date: str = Field(..., description="Fecha del evento (formato YYYY-MM-DD)")
    time: str = Field(default="", description="Hora del evento (formato HH:MM)")
    duration_minutes: int = Field(default=60, description="Duración estimada en minutos")
    participants: list[str] = Field(default_factory=list, description="Lista de participantes")
    location: str = Field(default="", description="Ubicación del evento")
    description: str = Field(default="", description="Descripción adicional")
    priority: str = Field(default="normal", description="Prioridad (low, normal, high)")

class CalendarValidatorAgent(BaseAgent):
    """Agente que valida si un mensaje es relacionado con eventos de calendario"""
    
    def __init__(self, name: str = "calendar_validator", description: str = "Valida eventos de calendario"):
        super().__init__(name, description)
        self.system_prompt = """Eres un especialista en reconocimiento de eventos de calendario. 
Tu tarea es determinar si un mensaje del usuario está relacionado con la creación, modificación o consulta de eventos de calendario.

Considera como eventos de calendario:
- Reuniones, citas, encuentros
- Eventos sociales (cumpleaños, bodas, fiestas)
- Recordatorios con fecha/hora específica
- Actividades programadas (cursos, clases, entrenamientos)
- Citas médicas, profesionales
- Viajes con fechas

NO consideres como eventos de calendario:
- Preguntas generales
- Tareas sin fecha específica
- Consultas de información
- Conversaciones casuales

Responde SOLO con JSON válido, sin texto adicional."""
    
    async def process(self, input_data: str, context: Dict[str, Any] = None) -> AgentResponse:
        try:
            # Crear el prompt con el esquema del modelo
            messages = [
                {"role": "system", "content": self.system_prompt + f"\n\nEsquema de respuesta:\n{CalendarValidationResult.model_json_schema()}"},
                {"role": "user", "content": f"Mensaje a analizar: {input_data}"}
            ]
            
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0.3,
                max_tokens=500
            )
            
            result_text = response.choices[0].message.content.strip()
            
            # Validar el JSON y crear el objeto
            validation_result = CalendarValidationResult.model_validate_json(result_text)
            
            # Crear respuesta del agente
            agent_response = AgentResponse(
                content=result_text,
                success=True,
                metadata={
                    "is_calendar_event": validation_result.is_calendar_event,
                    "confidence_score": validation_result.confidence_score,
                    "reasoning": validation_result.reasoning,
                    "model_used": model,
                    "tokens_used": response.usage.total_tokens if response.usage else 0
                }
            )
            
            self.add_to_history(input_data, agent_response, context)
            return agent_response
            
        except Exception as e:
            error_response = AgentResponse(
                content="",
                success=False,
                error_message=f"Error en validación de calendario: {str(e)}",
                metadata={"is_calendar_event": False, "confidence_score": 0.0}
            )
            self.add_to_history(input_data, error_response, context)
            return error_response

class CalendarExtractorAgent(BaseAgent):
    """Agente que extrae información detallada de eventos de calendario"""
    
    def __init__(self, name: str = "calendar_extractor", description: str = "Extrae detalles de eventos de calendario"):
        super().__init__(name, description)
        from datetime import datetime
        today = datetime.now().strftime("%Y-%m-%d")
        
        self.system_prompt = f"""Eres un especialista en extracción de información de eventos de calendario.
Tu tarea es extraer todos los detalles posibles de un mensaje que describe un evento de calendario.

Fecha actual: {today}

INSTRUCCIONES IMPORTANTES:
- Si no se especifica año, asume el año actual
- Si no se especifica hora, deja el campo time vacío  
- Para la duración, estima basándote en el tipo de evento
- Extrae todos los nombres mencionados como posibles participantes
- Si no hay información específica, usa valores por defecto sensatos

Responde SOLO con JSON válido, sin texto adicional."""
    
    async def process(self, input_data: str, context: Dict[str, Any] = None) -> AgentResponse:
        try:
            # Crear el prompt con el esquema del modelo
            messages = [
                {"role": "system", "content": self.system_prompt + f"\n\nEsquema de respuesta:\n{CalendarEventDetails.model_json_schema()}"},
                {"role": "user", "content": f"Extraer información del evento: {input_data}"}
            ]
            
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0.2,
                max_tokens=1000
            )
            
            result_text = response.choices[0].message.content.strip()
            
            # Validar el JSON y crear el objeto
            event_details = CalendarEventDetails.model_validate_json(result_text)
            
            # Crear respuesta del agente
            agent_response = AgentResponse(
                content=result_text,
                success=True,
                metadata={
                    "event_name": event_details.event_name,
                    "date": event_details.date,
                    "time": event_details.time,
                    "participants_count": len(event_details.participants),
                    "has_location": bool(event_details.location),
                    "model_used": model,
                    "tokens_used": response.usage.total_tokens if response.usage else 0,
                    "extracted_details": event_details.model_dump()
                }
            )
            
            self.add_to_history(input_data, agent_response, context)
            return agent_response
            
        except Exception as e:
            error_response = AgentResponse(
                content="",
                success=False,
                error_message=f"Error en extracción de calendario: {str(e)}"
            )
            self.add_to_history(input_data, error_response, context)
            return error_response

class CalendarResponseAgent(BaseAgent):
    """Agente que genera respuestas cuando no es un evento de calendario"""
    
    def __init__(self, name: str = "calendar_response", description: str = "Responde cuando no es evento de calendario"):
        super().__init__(name, description)
        self.system_prompt = """Eres un asistente amigable que ayuda a los usuarios cuando su mensaje no está relacionado con eventos de calendario.

Responde de manera útil explicando que no detectaste información de calendario y ofrece ayuda para reformular el mensaje si realmente querían crear un evento.

Mantén un tono profesional pero amigable."""
    
    async def process(self, input_data: str, context: Dict[str, Any] = None) -> AgentResponse:
        try:
            messages = [
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": f"El usuario escribió: {input_data}"}
            ]
            
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0.7,
                max_tokens=300
            )
            
            result_text = response.choices[0].message.content.strip()
            
            agent_response = AgentResponse(
                content=result_text,
                success=True,
                metadata={
                    "response_type": "no_calendar_event",
                    "model_used": model,
                    "tokens_used": response.usage.total_tokens if response.usage else 0
                }
            )
            
            self.add_to_history(input_data, agent_response, context)
            return agent_response
            
        except Exception as e:
            error_response = AgentResponse(
                content="Lo siento, hubo un error procesando tu mensaje.",
                success=False,
                error_message=f"Error en respuesta de calendario: {str(e)}"
            )
            self.add_to_history(input_data, error_response, context)
            return error_response