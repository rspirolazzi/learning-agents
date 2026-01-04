"""
Archivo principal del sistema de gestión de workflows de agentes.

Este archivo demuestra cómo configurar y ejecutar workflows usando
el orquestador y los agentes disponibles.
"""

import logging
from pathlib import Path

from orchestrator import WorkflowOrchestrator
from connectors import SQLConnector
from agents import DataExtractorAgent, DataTransformerAgent


def setup_logging():
    """Configura el sistema de logging."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('workflow_execution.log')
        ]
    )


def create_sql_connector():
    """
    Crea y configura un conector SQL con datos de ejemplo.
    
    Returns:
        SQLConnector: Conector SQL configurado
    """
    sql_config = {
        'host': 'localhost',
        'port': 5432,
        'database': 'example_db',
        'username': 'demo_user',
        'password': 'demo_password'  # En producción usar variables de entorno
    }
    
    connector = SQLConnector(sql_config)
    return connector


def create_agents(sql_connector):
    """
    Crea y configura los agentes del sistema.
    
    Args:
        sql_connector: Conector SQL para los agentes
        
    Returns:
        tuple: Tupla con los agentes creados (extractor, transformer)
    """
    # Crear agente extractor
    extractor_config = {
        'default_source': 'sql',
        'cache_enabled': True,
        'cache_ttl': 300
    }
    extractor = DataExtractorAgent("DataExtractor", extractor_config)
    extractor.add_connector('sql', sql_connector)
    
    # Crear agente transformador
    transformer_config = {
        'output_format': 'json',
        'validation_enabled': True
    }
    transformer = DataTransformerAgent("DataTransformer", transformer_config)
    
    return extractor, transformer


def run_example_workflow():
    """
    Ejecuta un workflow de ejemplo completo.
    """
    try:
        print("🚀 Iniciando Sistema de Gestión de Workflows de Agentes")
        print("=" * 60)
        
        # Configurar logging
        setup_logging()
        logger = logging.getLogger(__name__)
        
        # Crear ruta al archivo de configuración
        config_path = Path(__file__).parent / "workflow_config.json"
        
        # Crear orquestador
        print("\n📋 Creando orquestador...")
        orchestrator = WorkflowOrchestrator(str(config_path))
        
        # Crear conectores
        print("🔌 Configurando conectores...")
        sql_connector = create_sql_connector()
        
        # Conectar a la base de datos
        if sql_connector.connect():
            print("✅ Conexión SQL establecida")
        else:
            print("❌ Error en conexión SQL")
            return
        
        # Crear y registrar agentes
        print("🤖 Creando agentes...")
        extractor, transformer = create_agents(sql_connector)
        
        orchestrator.register_agent(extractor)
        orchestrator.register_agent(transformer)
        print(f"✅ Agentes registrados: {list(orchestrator.agents.keys())}")
        
        # Mostrar información del workflow
        print("\n📊 Información del Workflow:")
        workflow_info = orchestrator.get_workflow_info()
        print(f"   Nombre: {workflow_info['workflow_name']}")
        print(f"   Descripción: {workflow_info['description']}")
        print(f"   Pasos: {workflow_info['steps_count']}")
        
        # Ejecutar workflow con datos de ejemplo
        print("\n🔄 Ejecutando workflow...")
        print("-" * 40)
        
        # Ejemplo 1: Extraer información de usuario específico
        initial_data = {'user_id': 1}
        print(f"📥 Datos de entrada: {initial_data}")
        
        result = orchestrator.run_workflow(initial_data)
        
        print("\n📤 Resultado del workflow:")
        print(f"   Tipo: {type(result).__name__}")
        
        if isinstance(result, dict):
            if 'report_header' in result:
                print(f"   Reporte ID: {result['report_header'].get('report_id')}")
                print(f"   Generado: {result['report_header'].get('generated_at')}")
                
                if 'data_section' in result and 'user_information' in result['data_section']:
                    user_info = result['data_section']['user_information']
                    print(f"   Usuario: {user_info.get('name')} ({user_info.get('email')})")
            else:
                print(f"   Claves disponibles: {list(result.keys())}")
        
        print("\n✅ Workflow ejecutado exitosamente!")
        
        # Ejemplo adicional: Ejecutar con diferentes datos
        print("\n" + "=" * 60)
        print("🔄 Ejecutando segundo ejemplo...")
        
        # Cambiar a tarea de extracción de resumen
        orchestrator.workflow_steps[0].task = "extract_summary"
        orchestrator.workflow_steps[1].task = "aggregate_data"
        
        result2 = orchestrator.run_workflow({})
        
        print("📤 Resultado del segundo workflow:")
        if isinstance(result2, dict) and 'total_records' in result2:
            print(f"   Registros totales: {result2.get('total_records')}")
            print(f"   Estadísticas de edad: {result2.get('age_statistics')}")
        
        # Mostrar estadísticas de los agentes
        print("\n📈 Estadísticas de Agentes:")
        transformer_stats = transformer.get_transformation_stats()
        if 'total_transformations' in transformer_stats:
            print(f"   Transformaciones: {transformer_stats['total_transformations']}")
            print(f"   Tasa de éxito: {transformer_stats['success_rate']:.1f}%")
        
        # Cerrar conexiones
        sql_connector.disconnect()
        print("\n🔌 Conexiones cerradas")
        
        print("\n🎉 Demostración completada exitosamente!")
        
    except Exception as e:
        logger.error(f"Error durante la ejecución: {str(e)}")
        print(f"\n❌ Error: {str(e)}")
        print("🔍 Revisa el archivo 'workflow_execution.log' para más detalles")


def run_interactive_demo():
    """
    Ejecuta una demostración interactiva del sistema.
    """
    print("\n🎮 Modo Interactivo")
    print("=" * 40)
    
    try:
        # Configuración básica
        config_path = Path(__file__).parent / "workflow_config.json"
        orchestrator = WorkflowOrchestrator(str(config_path))
        
        sql_connector = create_sql_connector()
        sql_connector.connect()
        
        extractor, transformer = create_agents(sql_connector)
        orchestrator.register_agent(extractor)
        orchestrator.register_agent(transformer)
        
        while True:
            print("\n🔧 Opciones disponibles:")
            print("1. Extraer información de usuario")
            print("2. Generar resumen de datos")
            print("3. Mostrar información del workflow")
            print("4. Ejecutar workflow personalizado")
            print("5. Salir")
            
            choice = input("\n➤ Selecciona una opción (1-5): ").strip()
            
            if choice == "1":
                user_id = input("📝 Ingresa ID de usuario (1-3): ").strip()
                try:
                    user_id = int(user_id)
                    result = orchestrator.run_workflow({'user_id': user_id})
                    print(f"\n✅ Resultado: {result}")
                except ValueError:
                    print("❌ ID de usuario debe ser un número")
                    
            elif choice == "2":
                # Cambiar temporalmente las tareas
                original_tasks = [(step.task, step.agent_name) for step in orchestrator.workflow_steps]
                orchestrator.workflow_steps[0].task = "extract_summary"
                orchestrator.workflow_steps[1].task = "format_report"
                
                result = orchestrator.run_workflow({})
                print(f"\n✅ Resumen generado: {result}")
                
                # Restaurar tareas originales
                for i, (task, agent) in enumerate(original_tasks):
                    orchestrator.workflow_steps[i].task = task
                    
            elif choice == "3":
                info = orchestrator.get_workflow_info()
                print(f"\n📊 Información del Workflow:")
                for key, value in info.items():
                    print(f"   {key}: {value}")
                    
            elif choice == "4":
                print("\n🛠️ Workflow personalizado")
                agent_name = input("Agente (DataExtractor/DataTransformer): ").strip()
                task = input("Tarea: ").strip()
                
                if agent_name in orchestrator.agents:
                    agent = orchestrator.get_agent(agent_name)
                    result = agent.execute({}, task)
                    print(f"\n✅ Resultado: {result}")
                else:
                    print("❌ Agente no encontrado")
                    
            elif choice == "5":
                print("\n👋 ¡Hasta luego!")
                break
                
            else:
                print("❌ Opción no válida")
        
        sql_connector.disconnect()
        
    except KeyboardInterrupt:
        print("\n\n👋 Saliendo...")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")


if __name__ == "__main__":
    print("🎯 Sistema de Gestión de Workflows de Agentes")
    print("Versión 1.0.0")
    print("=" * 60)
    
    mode = input("Selecciona modo (1=Automático, 2=Interactivo): ").strip()
    
    if mode == "2":
        run_interactive_demo()
    else:
        run_example_workflow()