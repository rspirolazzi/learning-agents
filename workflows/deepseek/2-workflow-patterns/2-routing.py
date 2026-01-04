import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from logger import logger
from pydantic import BaseModel, Field
from client_openia import client, model
import json
from typing import Optional, Literal
from datetime import datetime


class CalendarRequestType(BaseModel):
    request_type:Literal["new_event", "modify_event", "other"] = Field(..., description="Tipo de solicitud: nuevo evento, modificar evento u otro")
    confidence_score: float = Field(..., description="Puntuación de confianza del modelo entre 0 y 1")
    description: str = Field(..., description="Descripción del evento o solicitud")

class NewEventDetails(BaseModel):
    name:str = Field(..., description="Nombre del evento")
    date: str = Field(..., description="Fecha del evento en formato YYYY-MM-DD")
    duration_minutes: int = Field(..., description="Duración del evento en minutos")
    participants: list[str] = Field(..., description="Lista de nombres de participantes")

class Change(BaseModel):
    field:str = Field(..., description="Campo a cambiar: nombre, fecha, duración o participantes")
    new_value:str = Field(..., description="Nuevo valor para el campo")

class ModifyEventDetails(BaseModel):
    event_identifier: str = Field(..., description="Identificador único del evento a modificar")
    changes: list[Change] = Field(..., description="Lista de cambios a realizar en el evento")
    participants_to_add: Optional[list[str]] = Field(None, description="Lista de participantes a añadir")
    participants_to_remove: Optional[list[str]] = Field(None, description="Lista de participantes a eliminar")

class CalendarResponse(BaseModel):
    success: bool = Field(..., description="Indica si la operación fue exitosa")
    message: str = Field(..., description="Mensaje de confirmación o error")
    calendar_link: Optional[str] = Field(None, description="Enlace al evento en el calendario, si aplica")

def route_calendar_request(user_input:str)->CalendarRequestType:
    logger.info("Routing calendar request...")
    logger.debug(f"User input: {user_input}")
    today = datetime.now().strftime("%Y-%m-%d")
    system_prompt = f"""Eres un asistente que clasifica solicitudes relacionadas con eventos de calendario. La fecha actual es {today}.
    Analiza la solicitud del usuario y determina si es para crear un nuevo evento, modificar un evento existente o si no está relacionada con eventos de calendario.
    
    Responde ÚNICAMENTE con un JSON válido que siga esta estructura:
    {CalendarRequestType.model_json_schema()}
    
    Si la solicitud no está relacionada con eventos de calendario, establece request_type como "other" y confidence_score como 0.
    
    IMPORTANTE: Responde SOLO con JSON válido, sin texto adicional, sin bloques de código markdown, sin ```json ni ```.
    {CalendarRequestType.model_json_schema()}
    """
    completion = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_input}
        ]
    )
    result = completion.choices[0].message.content
    logger.info(f"Routing result: {result}")
    return CalendarRequestType.model_validate_json(result)

def handle_new_event(description:str)->CalendarResponse:
    logger.info("Handling new event creation...")
    logger.debug(f"Event description: {description}")
    today = datetime.now().strftime("%Y-%m-%d")
    system_prompt = f"""Eres un asistente que extrae detalles de nuevos eventos de calendario a partir de descripciones de texto.
    Toma la descripción de un evento y extrae los detalles estructurados.
    
    Fecha de hoy: {today}
    
    Devuelve ÚNICAMENTE un JSON válido con esta estructura:
    {NewEventDetails.model_json_schema()}
    
    Si algún campo no está especificado, usa valores razonables por defecto.
    
    IMPORTANTE: Responde SOLO con JSON válido, sin texto adicional, sin bloques de código markdown, sin ```json ni ```."""
    completion = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": description}
        ]
    )
    result = completion.choices[0].message.content
    logger.info(f"New event details: {result}")
    event_details = NewEventDetails.model_validate_json(result)
    
    # Aquí iría la lógica para crear el evento en el calendario real
    # Por ahora, simulamos una creación exitosa
    calendar_link = f"https://calendar.example.com/event/{event_details.name.replace(' ', '_')}"
    return CalendarResponse(
        success=True,
        message=f"Evento '{event_details.name}' creado exitosamente para el {event_details.date}.",
        calendar_link=calendar_link
    )
def handle_modify_event(description:str)->CalendarResponse:
    logger.info("Handling event modification...")
    logger.debug(f"Modification description: {description}")
    today = datetime.now().strftime("%Y-%m-%d")
    system_prompt = f"""Eres un asistente que extrae detalles para modificar eventos de calendario a partir de descripciones de texto.
    Toma la descripción de la modificación y extrae los detalles estructurados.
    
    Fecha de hoy: {today}
    
    Devuelve ÚNICAMENTE un JSON válido con esta estructura:
    {ModifyEventDetails.model_json_schema()}
    
    Si algún campo no está especificado, usa valores razonables por defecto.
    
    IMPORTANTE: Responde SOLO con JSON válido, sin texto adicional, sin bloques de código markdown, sin ```json ni ```."""
    completion = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": description}
        ]
    )
    result = completion.choices[0].message.content
    logger.info(f"Modify event details: {result}")
    modify_details = ModifyEventDetails.model_validate_json(result)
    
    # Aquí iría la lógica para modificar el evento en el calendario real
    # Por ahora, simulamos una modificación exitosa
    return CalendarResponse(
        success=True,
        message=f"Evento '{modify_details.event_identifier}' modificado exitosamente.",
        calendar_link=None
    )

def process_calendar_request(user_input:str)->Optional[CalendarResponse]:
    route_result = route_calendar_request(user_input)
    logger.debug(f"Routed request: {route_result.json()}")
    
    if route_result.request_type == "new_event" and route_result.confidence_score > 0.7:
        return handle_new_event(route_result.description)
    elif route_result.request_type == "modify_event" and route_result.confidence_score > 0.7:
        return handle_modify_event(route_result.description)
    else:
        logger.info("Request not related to calendar events or low confidence.")
        return None
    

while True:
    user_input = input("Usuario: ")
    if user_input.lower() in ["exit", "quit"]:
        break
    result = process_calendar_request(user_input)
    if result:
        print(f"Asistente: {result.message}")
        if result.calendar_link:
            print(f"Enlace al calendario: {result.calendar_link}")
    else:
        print("No se detectó ningún evento de calendario en la entrada proporcionada.")

    print("\r\r\r\r")