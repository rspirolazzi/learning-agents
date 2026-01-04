"""
Script de inicio para la aplicación Streamlit ChatGPT.
Instala dependencias y ejecuta la aplicación.
"""

import subprocess
import sys
import os
from pathlib import Path

def install_requirements():
    """Instala las dependencias del proyecto."""
    print("📦 Instalando dependencias...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencias instaladas correctamente")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error instalando dependencias: {e}")
        return False

def check_env_file():
    """Verifica que el archivo .env exista y tenga la configuración básica."""
    env_path = Path(".env")
    
    if not env_path.exists():
        print("❌ Archivo .env no encontrado")
        print("📝 Crea un archivo .env con tu OPENAI_API_KEY")
        return False
    
    # Leer el archivo .env y verificar que tenga OPENAI_API_KEY
    with open(env_path, 'r') as f:
        content = f.read()
    
    if "OPENAI_API_KEY=" in content:
        # Verificar que no esté vacío
        for line in content.split('\n'):
            if line.startswith('OPENAI_API_KEY=') and len(line.split('=')[1].strip()) > 0:
                print("✅ OPENAI_API_KEY configurada")
                return True
        
        print("⚠️ OPENAI_API_KEY está vacía en el archivo .env")
        print("🔑 Agrega tu API key de OpenAI al archivo .env")
        return False
    else:
        print("❌ OPENAI_API_KEY no encontrada en .env")
        return False

def run_streamlit():
    """Ejecuta la aplicación Streamlit."""
    print("🚀 Iniciando aplicación Streamlit...")
    try:
        subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py", "--server.port=8501"])
    except KeyboardInterrupt:
        print("\n⏹️ Aplicación detenida por el usuario")
    except Exception as e:
        print(f"❌ Error ejecutando Streamlit: {e}")

def main():
    """Función principal del script de inicio."""
    print("🤖 ChatGPT con Streamlit - Script de Inicio")
    print("=" * 50)
    
    # Verificar archivo .env
    if not check_env_file():
        input("\n🔑 Configura tu OPENAI_API_KEY en el archivo .env y presiona Enter para continuar...")
        if not check_env_file():
            print("❌ No se puede continuar sin la API key configurada")
            return
    
    # Instalar dependencias
    if not install_requirements():
        print("❌ No se puede continuar sin las dependencias instaladas")
        return
    
    print("\n🎯 Todo listo para iniciar la aplicación")
    print("📱 La aplicación se abrirá en tu navegador en http://localhost:8501")
    print("⏹️ Presiona Ctrl+C para detener la aplicación")
    print("-" * 50)
    
    # Ejecutar Streamlit
    run_streamlit()

if __name__ == "__main__":
    main()