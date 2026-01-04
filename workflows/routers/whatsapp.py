from fastapi import APIRouter, Request, HTTPException, Query
from fastapi.responses import PlainTextResponse
import os
from dotenv import load_dotenv
import json
from typing import Dict, Any

load_dotenv()

router = APIRouter(
    prefix="/ws",
    tags=["whatsapp"],
    responses={404: {"description": "No encontrado"}},
)

WS_TOKEN = os.getenv("WS_TOKEN")

@router.get("/callback-ws")
async def verify_webhook(
    request: Request,
    hub_mode: str = Query(None, alias="hub.mode"),
    hub_challenge: str = Query(None, alias="hub.challenge"),
    hub_verify_token: str = Query(None, alias="hub.verify_token")
):
    """
    Endpoint para verificación del webhook de WhatsApp Business API
    Este endpoint es llamado por WhatsApp para verificar tu webhook
    """
    
    # Log de la request para debugging
    print(f"🔍 Verificación de webhook recibida:")
    print(f"   - Mode: {hub_mode}")
    print(f"   - Challenge: {hub_challenge}")
    print(f"   - Verify Token: {hub_verify_token}")
    
    # Verificar que el token coincida
    if not WS_TOKEN:
        print("❌ WS_TOKEN no configurado en .env")
        raise HTTPException(status_code=500, detail="Token de verificación no configurado")
    
    # Verificar el modo y token
    if hub_mode == "subscribe" and hub_verify_token == WS_TOKEN:
        print("✅ Webhook verificado exitosamente")
        return PlainTextResponse(content=hub_challenge, status_code=200)
    else:
        print("❌ Token de verificación inválido")
        print(f"   - Token esperado: {WS_TOKEN}")
        print(f"   - Token recibido: {hub_verify_token}")
        raise HTTPException(status_code=403, detail="Token de verificación inválido")

@router.post("/callback-ws")
async def receive_webhook(request: Request):
    """
    Endpoint para recibir webhooks de WhatsApp Business API
    Aquí se procesan los mensajes entrantes y eventos de WhatsApp
    """
    try:
        # Obtener el body de la request
        body = await request.body()
        webhook_data = json.loads(body)
        
        print(f"📨 Webhook recibido de WhatsApp:")
        print(f"   - Headers: {dict(request.headers)}")
        print(f"   - Body: {json.dumps(webhook_data, indent=2)}")
        
        # Procesar el webhook según el tipo
        if "entry" in webhook_data:
            for entry in webhook_data["entry"]:
                if "changes" in entry:
                    for change in entry["changes"]:
                        if change.get("field") == "messages":
                            await process_message_webhook(change["value"])
                        elif change.get("field") == "message_template_status_update":
                            await process_template_status_webhook(change["value"])
        
        # WhatsApp espera una respuesta 200 para confirmar recepción
        return {"status": "success", "message": "Webhook procesado correctamente"}
        
    except json.JSONDecodeError:
        print("❌ Error: Body del webhook no es JSON válido")
        raise HTTPException(status_code=400, detail="Invalid JSON")
    except Exception as e:
        print(f"❌ Error procesando webhook: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error procesando webhook: {str(e)}")

async def process_message_webhook(message_data: Dict[str, Any]):
    """Procesar webhooks de mensajes"""
    print(f"💬 Procesando mensaje de WhatsApp:")
    
    if "messages" in message_data:
        for message in message_data["messages"]:
            sender = message.get("from")
            message_type = message.get("type")
            timestamp = message.get("timestamp")
            
            print(f"   - De: {sender}")
            print(f"   - Tipo: {message_type}")
            print(f"   - Timestamp: {timestamp}")
            
            # Procesar según el tipo de mensaje
            if message_type == "text":
                text_content = message.get("text", {}).get("body", "")
                print(f"   - Texto: {text_content}")
                # Aquí puedes agregar lógica para responder automáticamente
                
            elif message_type == "image":
                image_id = message.get("image", {}).get("id", "")
                print(f"   - Image ID: {image_id}")
                
            elif message_type == "document":
                doc_id = message.get("document", {}).get("id", "")
                print(f"   - Document ID: {doc_id}")
    
    # Procesar estados de mensajes (entregado, leído, etc.)
    if "statuses" in message_data:
        for status in message_data["statuses"]:
            message_id = status.get("id")
            status_type = status.get("status")
            print(f"📊 Estado de mensaje {message_id}: {status_type}")

async def process_template_status_webhook(template_data: Dict[str, Any]):
    """Procesar webhooks de estado de plantillas"""
    print(f"📋 Procesando estado de plantilla:")
    print(f"   - Data: {json.dumps(template_data, indent=2)}")

@router.get("/status")
def webhook_status():
    """Endpoint para verificar el estado del webhook"""
    return {
        "status": "active",
        "webhook_configured": WS_TOKEN is not None,
        "token_length": len(WS_TOKEN) if WS_TOKEN else 0,
        "endpoints": {
            "verification": "/ws/callback-ws (GET)",
            "webhook": "/ws/callback-ws (POST)"
        }
    }

@router.get("/test")
def test_webhook_config():
    """Endpoint para probar la configuración del webhook"""
    if not WS_TOKEN:
        return {
            "error": "WS_TOKEN no configurado",
            "message": "Agrega WS_TOKEN=tu_token_aqui en tu archivo .env"
        }
    
    return {
        "status": "configurado",
        "token_configured": True,
        "token_preview": f"{WS_TOKEN[:4]}...{WS_TOKEN[-4:]}" if len(WS_TOKEN) > 8 else "****",
        "ready_for_whatsapp": True
    }