import sys
import os
import json
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from client_openia import client, model
from pydantic import BaseModel, Field
import requests

def get_weather(latitude, longitude):
    response = requests.get(f"https://api.open-meteo.com/v1/forecast?latitude={latitude}&longitude={longitude}&current=temperature_2m,wind_speed_10m&hourly=temperature_2m,relative_humidity_2m,wind_speed_10m")
    data = response.json()
    return data['current']

tools = [
    {
        "type": "function",
        "function":{
            "name":"get_weather",
            "description":"Obtiene el clima actual para una ubicación dada",
            "parameters":{
                "type":"object",
                "properties":{
                    "latitude":{
                        "type":"number",
                        "description":"Latitud de la ubicación"
                    },
                    "longitude":{
                        "type":"number",
                        "description":"Longitud de la ubicación"
                    }
                },
                "required":["latitude","longitude"],
                "additionalProperties": False
            },
            "strict": True
        }
    }
]
system_prompt = "Eres un asistente útil. Usa las herramientas cuando sea necesario."
messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": "¿Cuál es el clima actual en Buenos Aires latitud de 34° 35' 59\" S (Sur) y una longitud de 58° 22' 55\" O (Oeste), Argentina?"},
]
completion = client.chat.completions.create(
    model=model,
    messages=messages,
    tools=tools,
)

print(completion.model_dump())

def call_function(name, args):
    if name == "get_weather":
        return get_weather(**args)
    

for tool_call in completion.choices[0].message.tool_calls:
    name = tool_call.function.name
    args = json.loads(tool_call.function.arguments)
    messages.append(completion.choices[0].message)
    result = call_function(name, args)
    messages.append({"role": "tool", "tool_call_id": tool_call.id, "content": json.dumps(result)})

print(messages)

class WeatherResponse(BaseModel):
    temperature_2m: float = Field(..., description="Temperatura actual en grados Celsius")
    wind_speed_10m: float = Field(..., description="Velocidad del viento a 10 metros en km/h")


system_prompt = f"""Extrae la información del clima y devuélvela en formato JSON con esta estructura exacta:
{{
    "temperature_2m": "{WeatherResponse.model_fields['temperature_2m'].description}",
    "wind_speed_10m": "{WeatherResponse.model_fields['wind_speed_10m'].description}"
}}

Campos requeridos:
- temperature_2m: {WeatherResponse.model_fields['temperature_2m'].description}
- wind_speed_10m: {WeatherResponse.model_fields['wind_speed_10m'].description}

Responde únicamente con el JSON válido, sin texto adicional."""

messages[0] = {"role": "system", "content": system_prompt}

completion_2 = client.chat.completions.create(
    model=model,
    messages=messages,
    tools=tools,
)

final_response = completion_2.choices[0].message.content
print(final_response)