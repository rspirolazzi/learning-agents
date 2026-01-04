import sys
import os
import json
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from client_openia import client, model
from pydantic import BaseModel, Field

class CalendarEvent(BaseModel):
    name: str = Field(..., description="The name of the event")
    date: str = Field(..., description="The date of the event in YYYY-MM-DD format")
    participants: list[str] = Field(..., description="List of participants' names")

# Create a system prompt that requests JSON output matching CalendarEvent structure
system_prompt = f"""Extrae la información del evento y devuélvela en formato JSON con esta estructura exacta:
{{
    "name": "nombre del evento",
    "date": "fecha en formato YYYY-MM-DD", 
    "participants": ["lista", "de", "participantes"]
}}

Campos requeridos:
- name: {CalendarEvent.model_fields['name'].description}
- date: {CalendarEvent.model_fields['date'].description}  
- participants: {CalendarEvent.model_fields['participants'].description}

Responde únicamente con el JSON válido, sin texto adicional."""

completion = client.chat.completions.create(
    model=model,
    messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": "Alicia y Bob van a ir a ciencia el 15 de agosto."}
    ],
)

# Parse the JSON response and create a CalendarEvent object
response_text = completion.choices[0].message.content
try:
    event_data = json.loads(response_text)
    event = CalendarEvent(**event_data)
    print(event)
except json.JSONDecodeError as e:
    print(f"Error parsing JSON: {e}")
    print(f"Raw response: {response_text}")
except Exception as e:
    print(f"Error creating CalendarEvent: {e}")
    print(f"Parsed data: {event_data}")