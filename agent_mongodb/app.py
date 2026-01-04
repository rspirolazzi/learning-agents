"""
Aplicación Streamlit para chatear con ChatGPT.
Interfaz de usuario web para interactuar con OpenAI API.
"""

import streamlit as st
import time
from app_backend import (
    get_chat_backend, 
    initialize_session_state, 
    format_message_for_display
)
from typing import List, Dict

# Configuración de la página
st.set_page_config(
    page_title="ChatGPT con Streamlit",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

def main():
    """Función principal de la aplicación."""
    
    # Inicializar estado de la sesión
    initialize_session_state()
    
    # Obtener backend
    backend = st.session_state.backend
    
    # Título principal
    st.title("🤖 ChatGPT con Streamlit")
    st.markdown("---")
    
    # Verificar si el backend está listo
    if not backend.is_ready():
        st.error("❌ Error de conexión con OpenAI. Verifica tu API key en el archivo .env")
        st.stop()
    
    # Sidebar con configuraciones
    setup_sidebar(backend)
    
    # Área principal de chat
    setup_chat_area(backend)
    
    # Área de estadísticas (opcional)
    if st.session_state.get("show_stats", False):
        setup_stats_area(backend)


def setup_sidebar(backend):
    """Configura la barra lateral con opciones."""
    
    st.sidebar.header("⚙️ Configuración")
    
    # Selección de modelo
    available_models = backend.get_available_models()
    model = st.sidebar.selectbox(
        "🎯 Modelo de OpenAI",
        options=available_models,
        index=0 if "gpt-3.5-turbo" in available_models else 0,
        help="Selecciona el modelo de OpenAI a utilizar"
    )
    st.session_state.selected_model = model
    
    # Configuración de temperatura
    temperature = st.sidebar.slider(
        "🌡️ Temperatura",
        min_value=0.0,
        max_value=2.0,
        value=0.7,
        step=0.1,
        help="Controla la creatividad de las respuestas (0 = más determinista, 2 = más creativo)"
    )
    st.session_state.temperature = temperature
    
    # Configuración de tokens máximos
    max_tokens = st.sidebar.slider(
        "📝 Tokens máximos",
        min_value=100,
        max_value=4000,
        value=1000,
        step=100,
        help="Número máximo de tokens en la respuesta"
    )
    st.session_state.max_tokens = max_tokens
    
    # Prompt del sistema
    st.sidebar.subheader("🎭 Prompt del Sistema")
    system_prompt = st.sidebar.text_area(
        "Personaliza el comportamiento del asistente:",
        value=st.session_state.get("system_prompt", "Eres un asistente útil y amigable."),
        height=100,
        help="Define cómo debe comportarse el asistente"
    )
    st.session_state.system_prompt = system_prompt
    
    st.sidebar.markdown("---")
    
    # Opciones de conversación
    st.sidebar.subheader("💬 Conversación")
    
    col1, col2 = st.sidebar.columns(2)
    
    with col1:
        if st.button("🗑️ Limpiar Chat", use_container_width=True):
            clear_conversation()
    
    with col2:
        if st.button("💾 Guardar", use_container_width=True):
            save_conversation(backend)
    
    # Mostrar estadísticas
    show_stats = st.sidebar.checkbox("📊 Mostrar estadísticas", value=False)
    st.session_state.show_stats = show_stats
    
    st.sidebar.markdown("---")
    
    # Información de la sesión
    st.sidebar.subheader("ℹ️ Información")
    st.sidebar.text(f"ID de sesión: {st.session_state.session_id[:8]}...")
    
    # Contador de mensajes
    total_messages = len(st.session_state.conversation_history)
    st.sidebar.metric("Mensajes", total_messages)
    
    # Información de bases de datos
    st.sidebar.markdown("---")
    st.sidebar.subheader("🗄️ Bases de Datos")
    
    db_info = backend.get_database_info()
    if db_info.get("connected", False):
        st.sidebar.success("✅ MongoDB Conectado")
        
        # Info de base de datos de clientes
        cliente_db = db_info.get("cliente_db", {})
        st.sidebar.text(f"📊 Cliente DB: {cliente_db.get('name', 'N/A')}")
        st.sidebar.text(f"   Colecciones: {len(cliente_db.get('collections', []))}")
        
        # Info de base de datos de chats
        chats_db = db_info.get("chats_db", {})
        st.sidebar.text(f"💬 Chats DB: {chats_db.get('name', 'N/A')}")
        st.sidebar.text(f"   Colecciones: {len(chats_db.get('collections', []))}")
    else:
        st.sidebar.warning("⚠️ MongoDB No Disponible")


def setup_chat_area(backend):
    """Configura el área principal de chat."""
    
    # Container para el historial de chat
    chat_container = st.container()
    
    # Mostrar historial de conversación
    with chat_container:
        if st.session_state.conversation_history:
            st.subheader("💬 Conversación")
            
            for message in st.session_state.conversation_history:
                if message["role"] == "user":
                    with st.chat_message("user", avatar="👤"):
                        st.write(message["content"])
                elif message["role"] == "assistant":
                    with st.chat_message("assistant", avatar="🤖"):
                        st.write(message["content"])
        else:
            st.info("👋 ¡Hola! Escribe un mensaje para empezar a chatear con ChatGPT.")
    
    # Área de entrada de mensaje
    setup_message_input(backend)


def setup_message_input(backend):
    """Configura el área de entrada de mensajes."""
    
    # Container fijo en la parte inferior
    with st.container():
        st.markdown("---")
        
        # Formulario para el mensaje
        with st.form(key="message_form", clear_on_submit=True):
            col1, col2 = st.columns([6, 1])
            
            with col1:
                user_message = st.text_area(
                    "💭 Escribe tu mensaje:",
                    placeholder="Escribe aquí tu pregunta o mensaje...",
                    height=100,
                    key="user_input"
                )
            
            with col2:
                st.write("")  # Espaciado
                st.write("")  # Espaciado
                send_button = st.form_submit_button("🚀 Enviar", use_container_width=True)
        
        # Procesar mensaje cuando se envía
        if send_button and user_message.strip():
            process_message(backend, user_message.strip())


def process_message(backend, user_message: str):
    """
    Procesa un mensaje del usuario y obtiene la respuesta de ChatGPT.
    
    Args:
        backend: Instancia del backend
        user_message: Mensaje del usuario
    """
    
    # Agregar mensaje del usuario al historial
    st.session_state.conversation_history.append({
        "role": "user",
        "content": user_message
    })
    
    # Mostrar mensaje del usuario inmediatamente
    with st.chat_message("user", avatar="👤"):
        st.write(user_message)
    
    # Mostrar indicador de "escribiendo..."
    with st.chat_message("assistant", avatar="🤖"):
        with st.spinner("🤔 Pensando..."):
            
            # Obtener respuesta del backend
            result = backend.send_message(
                message=user_message,
                conversation_history=st.session_state.conversation_history[:-1],  # Excluir el último mensaje ya agregado
                model=st.session_state.selected_model,
                temperature=st.session_state.temperature,
                max_tokens=st.session_state.max_tokens,
                system_prompt=st.session_state.system_prompt
            )
            
            if result["success"]:
                # Mostrar respuesta
                response = result["response"]
                st.write(response)
                
                # Agregar respuesta al historial
                st.session_state.conversation_history.append({
                    "role": "assistant",
                    "content": response
                })
                
                # Mostrar información de uso si está disponible
                if result.get("usage"):
                    usage = result["usage"]
                    cost = result.get("estimated_cost", 0.0)
                    
                    st.caption(
                        f"📊 Tokens: {usage.get('total_tokens', 0)} | "
                        f"💰 Costo estimado: ${cost:.6f}"
                    )
                
                # Auto-guardar la conversación
                if backend.conversations_collection is not None:
                    backend.save_conversation(
                        st.session_state.session_id,
                        st.session_state.conversation_history,
                        {
                            "model": st.session_state.selected_model,
                            "temperature": st.session_state.temperature,
                            "max_tokens": st.session_state.max_tokens,
                            "last_usage": result.get("usage", {}),
                            "last_cost": result.get("estimated_cost", 0.0)
                        }
                    )
                
            else:
                # Mostrar error
                st.error(f"❌ Error: {result['error']}")
                
                # Remover el mensaje del usuario del historial si hubo error
                st.session_state.conversation_history.pop()
    
    # Forzar rerun para actualizar la interfaz
    st.rerun()


def setup_stats_area(backend):
    """Configura el área de estadísticas."""
    
    st.markdown("---")
    st.subheader("📊 Estadísticas de la Conversación")
    
    stats = backend.get_conversation_stats(st.session_state.conversation_history)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("📝 Total Mensajes", stats.get("total_messages", 0))
    
    with col2:
        st.metric("👤 Mensajes Usuario", stats.get("user_messages", 0))
    
    with col3:
        st.metric("🤖 Respuestas Asistente", stats.get("assistant_messages", 0))
    
    with col4:
        st.metric("🔢 Tokens Totales", stats.get("total_tokens", 0))
    
    # Gráfico simple de distribución de mensajes
    if stats.get("total_messages", 0) > 0:
        import pandas as pd
        
        df = pd.DataFrame({
            'Tipo': ['Usuario', 'Asistente'],
            'Cantidad': [stats.get("user_messages", 0), stats.get("assistant_messages", 0)]
        })
        
        st.bar_chart(df.set_index('Tipo'))


def clear_conversation():
    """Limpia la conversación actual."""
    backend = st.session_state.backend
    
    # Limpiar historial en memoria
    st.session_state.conversation_history = []
    
    # Limpiar de la base de datos
    backend.clear_conversation(st.session_state.session_id)
    
    st.success("🗑️ Conversación limpiada")
    time.sleep(1)
    st.rerun()


def save_conversation(backend):
    """Guarda la conversación manualmente."""
    if st.session_state.conversation_history:
        success = backend.save_conversation(
            st.session_state.session_id,
            st.session_state.conversation_history,
            {
                "manual_save": True,
                "model": st.session_state.get("selected_model", "gpt-3.5-turbo"),
                "temperature": st.session_state.get("temperature", 0.7),
                "max_tokens": st.session_state.get("max_tokens", 1000)
            }
        )
        
        if success:
            st.success("💾 Conversación guardada")
        else:
            st.warning("⚠️ No se pudo guardar (MongoDB no disponible)")
    else:
        st.info("ℹ️ No hay conversación para guardar")
    
    time.sleep(1)


# Ejecutar la aplicación
if __name__ == "__main__":
    main()