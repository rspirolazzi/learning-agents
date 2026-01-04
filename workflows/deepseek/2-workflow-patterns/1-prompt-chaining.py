import json
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from client_openia import client, model
from logger import logger
from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field


class EventExtraction(BaseModel):
    description: str = Field(..., description="Descripción del evento")
    is_calendar_event: bool = Field(..., description="Indica si es un evento de calendario")
    confidence_score: float = Field(..., description="Puntuación de confianza del modelo entre 0 y 1")

class EventDetails(BaseModel):
    name:str = Field(..., description="Nombre del evento")
    date: str = Field(..., description="Fecha del evento en formato YYYY-MM-DD")
    duration_minutes: int = Field(..., description="Duración del evento en minutos")
    participants: list[str] = Field(..., description="Lista de nombres de participantes")

class EventConfirmation(BaseModel):
    confirmation_message:str = Field(..., description="Mensaje de confirmación del evento")
    calendar_link:str = Field(..., description="Enlace al evento en el calendario")


def extract_event_info(user_input:str)->EventExtraction:
    logger.info("Extracting event info...")
    logger.debug(f"User input: {user_input}")
    today = datetime.now().strftime("%Y-%m-%d")
    system_prompt = f""" Eres un asistente que extrae información de eventos de calendario de descripciones de texto. La fecha actual es {today}.
    IMPORTANTE: Responde SOLO con JSON válido, sin texto adicional, sin bloques de código markdown, sin ```json ni ```.
    {EventExtraction.model_json_schema()}
    """
    completion = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_input}
        ]
    )
    result = completion.choices[0].message.content
    logger.info(f"Extraction result: {result}")
    return EventExtraction.model_validate_json(result)

def parse_event_details(description:str)->EventDetails:
    logger.info("Parsing event details...")
    logger.debug(f"Event description: {description}")
    today = datetime.now().strftime("%Y-%m-%d")
    system_prompt = f"""Eres un asistente que parsea detalles específicos de eventos de calendario.
    Toma la descripción de un evento y extrae los detalles estructurados.
    
    Fecha de hoy: {today}
    
    Devuelve ÚNICAMENTE un JSON válido con esta estructura:
    {EventDetails.model_json_schema()}
    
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
    logger.info(f"Parsed event details: {result}")
    return EventDetails.model_validate_json(result)


def generate_confirmation(details:EventDetails)->EventConfirmation:
    logger.info("Generating event confirmation...")
    logger.debug(f"Event details: {details.model_dump_json()}")
    system_prompt = f"""Eres un asistente que genera mensajes de confirmación para eventos de calendario. 
    Toma los detalles de un evento y genera un mensaje de confirmación amigable.
    
    Devuelve ÚNICAMENTE un JSON válido con esta estructura:
    {EventConfirmation.model_json_schema()}
    
    El mensaje debe ser natural y confirmatorio.
    
    IMPORTANTE: Responde SOLO con JSON válido, sin texto adicional, sin bloques de código markdown, sin ```json ni ```."""
    
    user_prompt = f"Genera un mensaje de confirmación para el siguiente evento: {details.model_dump_json()}"
    completion = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
    )
    result = completion.choices[0].message.content
    logger.info(f"Generated confirmation: {result}")
    return EventConfirmation.model_validate_json(result)


def process_calendar_request(user_input:str)->Optional[EventConfirmation]:
    logger.info("Processing calendar request...")
    logger.debug(f"User input: {user_input}")

    initial_extraction = extract_event_info(user_input)

    if not initial_extraction.is_calendar_event or initial_extraction.confidence_score < 0.7:
        logger.warning("No se detectó un evento de calendario con suficiente confianza.")
        return None
    
    logger.info("Evento de calendario detectado, procediendo a analizar detalles...")
    event_details = parse_event_details(initial_extraction.description)

    confirmation = generate_confirmation(event_details)
    logger.info("Solicitud de calendario procesada con éxito.")
    return confirmation


while True:
    user_input = input("Describe tu evento de calendario (o 'salir' para terminar): ")
    if user_input.lower() == 'salir':
        break

    result = process_calendar_request(user_input)

    if result:
        print(f"Confirmación del evento: {result.confirmation_message}")
        if result.calendar_link:
            print(f"Enlace al calendario: {result.calendar_link}")
    else:
        print("No se detectó ningún evento de calendario en la entrada proporcionada.")

    print("\r\r\r\r")