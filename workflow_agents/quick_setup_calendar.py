"""
Configuración rápida para workflow de calendario
Este archivo muestra exactamente tu caso de uso: 2 agentes con lógica condicional
"""

import asyncio
from workflows.simple_workflow import SimpleWorkflow
from agents.calendar_agents import CalendarValidatorAgent, CalendarExtractorAgent, CalendarResponseAgent

async def setup_calendar_workflow():
    """
    Configuración exacta para tu caso de uso:
    - Agente 1: Verifica si es mensaje de calendario
    - Agente 2: Extrae información si Agente 1 es true
    - Si Agente 1 es false: termina con respuesta amigable
    """
    
    print("🛠️  Configurando Workflow de Calendario")
    print("=" * 50)
    
    # 1. Crear los agentes
    print("1. Creando agentes...")
    agente_validador = CalendarValidatorAgent(
        name="verificador_calendario",
        description="Verifica si el mensaje es sobre eventos de calendario"
    )
    
    agente_extractor = CalendarExtractorAgent(
        name="extractor_calendario", 
        description="Extrae detalles del evento de calendario"
    )
    
    agente_respuesta = CalendarResponseAgent(
        name="respuesta_no_calendario",
        description="Responde cuando NO es un evento de calendario"
    )
    
    # 2. Crear el workflow
    print("2. Configurando workflow...")
    workflow = SimpleWorkflow(
        name="procesamiento_calendario",
        description="Workflow condicional para procesamiento de calendario"
    )
    
    # 3. Configurar la lógica exacta que pediste
    print("3. Estableciendo lógica condicional...")
    workflow.create_conditional_branch_workflow(
        # Configuración del Agente 1 (Validador)
        validator_config={
            'name': 'validador',
            'agent': agente_validador,
            'condition': {
                'field': 'last_response.metadata.is_calendar_event',  # Campo a evaluar
                'operator': 'eq',                                     # Operador de comparación
                'value': True,                                        # Valor esperado
                'description': 'Verificar si es un evento de calendario'
            }
        },
        
        # Configuración del Agente 2 (Extractor) - Se ejecuta si Agente 1 es TRUE
        processor_config={
            'name': 'extractor',
            'agent': agente_extractor,
            'output_mapping': {
                'evento_extraido': 'response.metadata.extracted_details'
            }
        },
        
        # Configuración del paso de fallo - Se ejecuta si Agente 1 es FALSE
        failure_step_config={
            'name': 'respuesta',
            'agent': agente_respuesta
        }
    )
    
    print("✅ Workflow configurado correctamente")
    print("\n📋 Flujo de ejecución:")
    print("   1. Agente Validador analiza el mensaje")
    print("   2a. Si es evento de calendario (TRUE) → Agente Extractor")
    print("   2b. Si NO es evento de calendario (FALSE) → Agente Respuesta")
    print("   3. Fin del workflow")
    
    return workflow

async def test_workflow_cases():
    """Prueba el workflow con casos reales"""
    
    workflow = await setup_calendar_workflow()
    
    # Casos de prueba que representan tu escenario
    casos_prueba = [
        {
            "descripcion": "❌ NO es calendario - Saludo general",
            "input": "Hola, ¿cómo estás? ¿Qué tal tu día?",
            "flujo_esperado": "Validador → Respuesta (FALSE)"
        },
        {
            "descripcion": "✅ SÍ es calendario - Reunión de trabajo", 
            "input": "Necesito agendar una reunión con el equipo de desarrollo para revisar el proyecto el viernes a las 2pm",
            "flujo_esperado": "Validador → Extractor (TRUE)"
        },
        {
            "descripcion": "❌ NO es calendario - Pregunta técnica",
            "input": "¿Cómo puedo configurar Python en mi computadora?",
            "flujo_esperado": "Validador → Respuesta (FALSE)"
        },
        {
            "descripcion": "✅ SÍ es calendario - Cita médica",
            "input": "Tengo cita con el dentista el martes 15 a las 10:30am, recordarme por favor",
            "flujo_esperado": "Validador → Extractor (TRUE)"
        }
    ]
    
    print("\n🧪 PRUEBAS DEL WORKFLOW")
    print("=" * 50)
    
    for i, caso in enumerate(casos_prueba, 1):
        print(f"\n📝 Caso {i}: {caso['descripcion']}")
        print(f"📥 Input: '{caso['input']}'")
        print(f"🔄 Flujo esperado: {caso['flujo_esperado']}")
        
        try:
            # Ejecutar el workflow
            resultado = await workflow.execute(caso['input'])
            
            # Analizar qué pasó
            pasos_ejecutados = [workflow.steps[step.step_id].name for step in resultado.steps_executed]
            print(f"✅ Pasos ejecutados: {' → '.join(pasos_ejecutados)}")
            print(f"⏱️  Tiempo: {resultado.total_execution_time_ms:.0f}ms")
            print(f"📊 Estado: {resultado.status}")
            
            # Mostrar resultado específico
            if len(resultado.steps_executed) >= 2:
                segundo_paso = resultado.steps_executed[1]
                if 'extractor' in workflow.steps[segundo_paso.step_id].name:
                    # Se ejecutó el extractor
                    detalles = segundo_paso.agent_response.metadata.get('extracted_details', {})
                    print(f"🎯 Evento extraído: {detalles.get('event_name', 'N/A')}")
                    print(f"📅 Fecha: {detalles.get('date', 'N/A')}")
                    if detalles.get('time'):
                        print(f"🕐 Hora: {detalles.get('time')}")
                else:
                    # Se ejecutó la respuesta
                    print(f"💬 Respuesta: {segundo_paso.agent_response.content[:100]}...")
            
            # Verificar si el flujo fue el esperado
            primer_paso = resultado.steps_executed[0]
            es_calendario = primer_paso.agent_response.metadata.get('is_calendar_event', False)
            
            if es_calendario and 'extractor' in pasos_ejecutados:
                print("✅ Flujo correcto: Detectó calendario y extrajo información")
            elif not es_calendario and 'respuesta' in pasos_ejecutados:
                print("✅ Flujo correcto: No detectó calendario y dio respuesta apropiada")
            else:
                print("⚠️ Flujo inesperado")
                
        except Exception as e:
            print(f"❌ Error: {e}")
        
        print("-" * 50)
    
    print("\n🎉 Pruebas completadas")
    print("\n💡 Tu workflow está listo para usar!")
    print("   - Copia este código y adáptalo a tus necesidades")
    print("   - Puedes agregar más agentes o cambiar las condiciones")
    print("   - El sistema es completamente extensible")

if __name__ == "__main__":
    asyncio.run(test_workflow_cases())