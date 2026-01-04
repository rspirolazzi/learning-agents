import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from client_openia import client, model

completion = client.chat.completions.create(
    model=model,
    messages=[
        {"role": "system", "content": "Eres un asistente útil."},
        {
            "role": "user",
            "content": "¿Cuál es la capital de Francia?"
        }
    ]
)

response = completion.choices[0].message.content
print(response)