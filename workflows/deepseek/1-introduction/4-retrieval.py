import sys
import os
import json
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from client_openia import client, model
from pydantic import BaseModel, Field
import requests


def search_kb(question:str):
    with open("1-introduction/kb.json", "r", encoding="utf-8") as f:
        return json.load(f)
    
tools = [
    {
        "type": "function",
        "function":{
            "name":"search_kb",
            "description":"Busca en la base de conocimiento para encontrar información relevante",
            "parameters":{
                "type":"object",
                "properties":{
                    "question":{
                        "type":"string",
                        "description":"La pregunta o consulta del usuario"
                    }
                },
                "required":["question"],
                "additionalProperties": False
            },
            "strict": True
        }
    }
]
system_prompt = "Eres un asistente útil que responde preguntas de nuevas bases de datos de conocimiento. Usa las herramientas cuando sea necesario."
messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": "Cual es la politica de devolucion?"},
]

completion = client.chat.completions.create(
    model=model,    
    messages=messages,
    tools=tools,
)

print(completion.model_dump())


def call_function(name, args):
    if name == "search_kb":
        return search_kb(**args)

# Verificar si hay tool_calls antes de procesarlos
if completion.choices[0].message.tool_calls:
    for tool_call in completion.choices[0].message.tool_calls:
        name = tool_call.function.name
        args = json.loads(tool_call.function.arguments)
        messages.append(completion.choices[0].message)
        function_response = call_function(name, args)
        messages.append({
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": json.dumps(function_response)
        })

    class KBResponse(BaseModel):
        answer: str = Field(..., description="La respuesta a la pregunta del usuario basada en la base de conocimiento")
        source: str = Field(..., description="La fuente de donde se obtuvo la información")

    system_prompt = f"""Usa la información proporcionada por la función para responder la pregunta del usuario. Devuelve la respuesta en formato JSON con esta estructura exacta:
{{
    "answer": "La respuesta detallada a la pregunta del usuario basada en la base de conocimiento",
    "source": "La fuente específica de donde se obtuvo la información"
}}

Campos requeridos:
- answer: {KBResponse.model_fields['answer'].description}
- source: {KBResponse.model_fields['source'].description}

Responde únicamente con el JSON válido, sin texto adicional."""

    messages[0] = {"role": "system", "content": system_prompt}

    second_completion = client.chat.completions.create(
        model=model,
        messages=messages
    )

    print(second_completion.model_dump())
    
    # Intentar parsear la respuesta como JSON
    response_content = second_completion.choices[0].message.content
    try:
        response_data = json.loads(response_content)
        kb_response = KBResponse(**response_data)
        print(f"\nRespuesta estructurada:")
        print(f"Answer: {kb_response.answer}")
        print(f"Source: {kb_response.source}")
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON: {e}")
        print(f"Raw response: {response_content}")
    except Exception as e:
        print(f"Error creating KBResponse: {e}")
        print(f"Raw response: {response_content}")
else:
    print("No se detectaron tool_calls en la respuesta")