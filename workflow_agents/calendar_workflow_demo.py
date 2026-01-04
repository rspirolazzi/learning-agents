"""
Ejemplo de workflow de calendario - Demuestra el uso del sistema de workflows
"""

import asyncio
import json
from workflows.simple_workflow import SimpleWorkflow
from agents.calendar_agents import CalendarValidatorAgent, CalendarExtractorAgent, CalendarResponseAgent

async def demo_calendar_workflow():
    """Demuestra el workflow de procesamiento de calendario"""
    
    print("🗓️  DEMO: Workflow de Procesamiento de Calendario")
    print("=" * 60)
    
    # Crear los agentes
    validator = CalendarValidatorAgent()
    extractor = CalendarExtractorAgent()
    responder = CalendarResponseAgent()
    
    # Crear el workflow
    workflow = SimpleWorkflow(
        name="calendar_processing",
        description="Procesa mensajes para identificar y extraer eventos de calendario"
    )
    
    # Configurar el workflow usando el método create_conditional_branch_workflow
    workflow.create_conditional_branch_workflow(
        validator_config={
            'name': 'validator',
            'agent': validator,
            'condition': {
                'field': 'last_response.metadata.is_calendar_event',
                'operator': 'eq',
                'value': True,
                'description': 'Verificar si es un evento de calendario'
            },
            'output_mapping': {
                'validation_result': 'response.metadata'
            }
        },
        processor_config={
            'name': 'extractor',
            'agent': extractor,
            'output_mapping': {
                'final_output': 'response.metadata.extracted_details'
            }
        },
        failure_step_config={
            'name': 'responder',
            'agent': responder,
            'output_mapping': {
                'final_output': 'response.content'
            }
        }
    )
    
    # Mostrar resumen del workflow
    print("\n📋 Resumen del Workflow:")
    for i, step in enumerate(workflow.get_step_summary(), 1):
        print(f"  {i}. {step['name']} ({step['type']})")
        if step['agent_name']:
            print(f"     Agente: {step['agent_name']}")
        if step['has_condition']:
            print(f"     Tiene condición: Sí")
        if step['next_step']:
            print(f"     Siguiente paso: {step['next_step']}")
        if step['else_step']:
            print(f"     Paso alternativo: {step['else_step']}")
        print()
    
    # Casos de prueba
    test_cases = [
        {
            "input": "Hola, ¿cómo estás?",
            "expected": "No es evento de calendario"
        },
        {
            "input": "Necesito programar una reunión con el equipo para el viernes a las 2pm",
            "expected": "Es evento de calendario"
        },
        {
            "input": "Tengo una cita médica el próximo martes a las 10:30 con el Dr. García",
            "expected": "Es evento de calendario"
        },
        {
            "input": "¿Cuál es la capital de Francia?",
            "expected": "No es evento de calendario"
        },
        {
            "input": "Recordarme que tengo el cumpleaños de Ana el 15 de diciembre",
            "expected": "Es evento de calendario"
        }
    ]
    
    print("🧪 Ejecutando casos de prueba:")
    print("-" * 40)
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n📝 Caso {i}: {test_case['expected']}")
        print(f"Input: '{test_case['input']}'")
        
        try:
            # Ejecutar el workflow
            execution = await workflow.execute(test_case['input'])
            
            # Mostrar resultados
            print(f"Estado: {execution.status}")
            print(f"Tiempo de ejecución: {execution.total_execution_time_ms:.2f} ms")
            print(f"Pasos ejecutados: {len(execution.steps_executed)}")
            
            # Mostrar detalles de cada paso
            for j, step_exec in enumerate(execution.steps_executed, 1):
                step_name = workflow.steps[step_exec.step_id].name
                print(f"  Paso {j} ({step_name}): {step_exec.status}")
                
                if step_exec.agent_response:
                    if step_exec.step_id == execution.steps_executed[0].step_id:  # Primer paso (validator)
                        is_calendar = step_exec.agent_response.metadata.get('is_calendar_event', False)
                        confidence = step_exec.agent_response.metadata.get('confidence_score', 0)
                        print(f"    Es evento de calendario: {is_calendar}")
                        print(f"    Confianza: {confidence:.2f}")
                        if 'reasoning' in step_exec.agent_response.metadata:
                            print(f"    Razonamiento: {step_exec.agent_response.metadata['reasoning']}")
                    
                    elif len(execution.steps_executed) > 1 and j == 2:  # Segundo paso
                        if 'extracted_details' in step_exec.agent_response.metadata:
                            details = step_exec.agent_response.metadata['extracted_details']
                            print(f"    Evento extraído: {details.get('event_name', 'N/A')}")
                            print(f"    Fecha: {details.get('date', 'N/A')}")
                            print(f"    Hora: {details.get('time', 'No especificada')}")
                            if details.get('participants'):
                                print(f"    Participantes: {', '.join(details['participants'])}")
                        else:
                            # Es una respuesta de no-calendario
                            print(f"    Respuesta: {step_exec.agent_response.content[:100]}...")
            
            # Mostrar resultado final
            if execution.final_output:
                print(f"\n💡 Resultado final disponible")
                if isinstance(execution.final_output, dict) and 'event_name' in execution.final_output:
                    print(f"   Evento creado: {execution.final_output['event_name']}")
                elif isinstance(execution.final_output, str):
                    print(f"   Respuesta: {execution.final_output[:100]}...")
            
        except Exception as e:
            print(f"❌ Error: {e}")
        
        print("-" * 40)
    
    print("\n🎉 Demo completada")
    
    # Mostrar estadísticas de los agentes
    print("\n📊 Estadísticas de agentes:")
    for agent_name, agent in workflow.agents.items():
        history = agent.get_history()
        print(f"  {agent_name}: {len(history)} interacciones")

async def demo_simple_linear_workflow():
    """Demuestra un workflow lineal simple"""
    
    print("\n🔄 DEMO: Workflow Lineal Simple")
    print("=" * 40)
    
    # Crear agentes
    validator = CalendarValidatorAgent()
    extractor = CalendarExtractorAgent()
    
    # Crear workflow lineal
    workflow = SimpleWorkflow("linear_calendar", "Workflow lineal de calendario")
    
    agents_config = [
        {
            'name': 'validator',
            'agent': validator,
            'output_mapping': {'validation_result': 'response.metadata'}
        },
        {
            'name': 'extractor', 
            'agent': extractor,
            'condition': {
                'field': 'validation_result.is_calendar_event',
                'operator': 'eq',
                'value': True,
                'description': 'Solo procesar si es evento de calendario'
            },
            'output_mapping': {'final_result': 'response.metadata.extracted_details'}
        }
    ]
    
    workflow.create_linear_workflow(agents_config)
    
    test_input = "Reunión de proyecto mañana a las 3pm con Juan y María"
    print(f"Input: {test_input}")
    
    execution = await workflow.execute(test_input)
    print(f"Estado: {execution.status}")
    print(f"Pasos ejecutados: {len(execution.steps_executed)}")
    
    for step_exec in execution.steps_executed:
        step_name = workflow.steps[step_exec.step_id].name
        print(f"  {step_name}: {step_exec.status}")

if __name__ == "__main__":
    asyncio.run(demo_calendar_workflow())
    asyncio.run(demo_simple_linear_workflow())