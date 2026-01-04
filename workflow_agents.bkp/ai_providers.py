"""
Configuraciones específicas para diferentes proveedores de IA

Este archivo contiene configuraciones predefinidas para facilitar
el cambio entre diferentes proveedores de API compatibles con OpenAI.
"""

import os
from typing import Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class ProviderConfig:
    """
    Configuración para un proveedor de API específico
    """
    name: str
    base_url: str
    default_model: str
    api_key_env_var: str = "OPENAI_API_KEY"
    supports_streaming: bool = True
    supports_function_calling: bool = True
    max_context_length: int = 4096
    pricing_per_1k_tokens: Dict[str, float] = None
    description: str = ""
    
    def __post_init__(self):
        if self.pricing_per_1k_tokens is None:
            self.pricing_per_1k_tokens = {"input": 0.0, "output": 0.0}


class AIProviders:
    """
    Configuraciones predefinidas para diferentes proveedores de IA
    """
    
    # OpenAI Oficial
    OPENAI = ProviderConfig(
        name="OpenAI",
        base_url="https://api.openai.com/v1",
        default_model="gpt-4",
        supports_streaming=True,
        supports_function_calling=True,
        max_context_length=8192,
        pricing_per_1k_tokens={"input": 0.03, "output": 0.06},
        description="Proveedor oficial de OpenAI con modelos GPT-4 y GPT-3.5-turbo"
    )
    
    # DeepSeek
    DEEPSEEK = ProviderConfig(
        name="DeepSeek",
        base_url="https://api.deepseek.com/v1",
        default_model="deepseek-chat",
        supports_streaming=True,
        supports_function_calling=True,
        max_context_length=32768,
        pricing_per_1k_tokens={"input": 0.0014, "output": 0.0028},
        description="DeepSeek - Excelente para programación y análisis de código"
    )
    
    # DeepSeek Coder (especializado en código)
    DEEPSEEK_CODER = ProviderConfig(
        name="DeepSeek Coder",
        base_url="https://api.deepseek.com/v1",
        default_model="deepseek-coder",
        supports_streaming=True,
        supports_function_calling=True,
        max_context_length=16384,
        pricing_per_1k_tokens={"input": 0.0014, "output": 0.0028},
        description="DeepSeek Coder - Optimizado específicamente para tareas de programación"
    )
    
    # Anthropic Claude (via compatible API)
    CLAUDE_COMPATIBLE = ProviderConfig(
        name="Claude Compatible",
        base_url="https://api.anthropic.com/v1",
        default_model="claude-3-sonnet-20240229",
        api_key_env_var="ANTHROPIC_API_KEY",
        supports_streaming=True,
        supports_function_calling=False,
        max_context_length=200000,
        pricing_per_1k_tokens={"input": 0.003, "output": 0.015},
        description="Claude via API compatible con OpenAI"
    )
    
    # Ollama Local
    OLLAMA = ProviderConfig(
        name="Ollama Local",
        base_url="http://localhost:11434/v1",
        default_model="llama2",
        api_key_env_var="OLLAMA_API_KEY",  # No necesaria para local
        supports_streaming=True,
        supports_function_calling=False,
        max_context_length=4096,
        pricing_per_1k_tokens={"input": 0.0, "output": 0.0},
        description="Ollama ejecutándose localmente - Gratis pero requiere configuración local"
    )
    
    # OpenRouter (múltiples modelos)
    OPENROUTER = ProviderConfig(
        name="OpenRouter",
        base_url="https://openrouter.ai/api/v1",
        default_model="openai/gpt-3.5-turbo",
        api_key_env_var="OPENROUTER_API_KEY",
        supports_streaming=True,
        supports_function_calling=True,
        max_context_length=4096,
        pricing_per_1k_tokens={"input": 0.002, "output": 0.002},
        description="OpenRouter - Acceso a múltiples modelos de diferentes proveedores"
    )
    
    # Together AI
    TOGETHER = ProviderConfig(
        name="Together AI",
        base_url="https://api.together.xyz/v1",
        default_model="meta-llama/Llama-2-7b-chat-hf",
        api_key_env_var="TOGETHER_API_KEY",
        supports_streaming=True,
        supports_function_calling=False,
        max_context_length=4096,
        pricing_per_1k_tokens={"input": 0.0002, "output": 0.0002},
        description="Together AI - Modelos open source a precios competitivos"
    )


class ProviderManager:
    """
    Gestor para cambiar entre diferentes proveedores fácilmente
    """
    
    def __init__(self):
        self.current_provider: Optional[ProviderConfig] = None
        self.available_providers = {
            "openai": AIProviders.OPENAI,
            "deepseek": AIProviders.DEEPSEEK,
            "deepseek-coder": AIProviders.DEEPSEEK_CODER,
            "claude": AIProviders.CLAUDE_COMPATIBLE,
            "ollama": AIProviders.OLLAMA,
            "openrouter": AIProviders.OPENROUTER,
            "together": AIProviders.TOGETHER,
        }
    
    def set_provider(self, provider_name: str) -> ProviderConfig:
        """
        Configura un proveedor específico
        
        Args:
            provider_name: Nombre del proveedor
            
        Returns:
            ProviderConfig: Configuración del proveedor
        """
        if provider_name not in self.available_providers:
            available = ", ".join(self.available_providers.keys())
            raise ValueError(f"Proveedor '{provider_name}' no disponible. Disponibles: {available}")
        
        config = self.available_providers[provider_name]
        self.current_provider = config
        
        # Configurar variables de entorno
        os.environ["OPENAI_BASE_URL"] = config.base_url
        os.environ["OPENAI_MODEL"] = config.default_model
        
        # Verificar API key
        api_key = os.getenv(config.api_key_env_var)
        if not api_key and provider_name != "ollama":
            print(f"⚠️  Advertencia: {config.api_key_env_var} no está configurada")
        
        print(f"✅ Proveedor configurado: {config.name}")
        print(f"   Base URL: {config.base_url}")
        print(f"   Modelo por defecto: {config.default_model}")
        print(f"   Contexto máximo: {config.max_context_length:,} tokens")
        
        return config
    
    def get_current_provider(self) -> Optional[ProviderConfig]:
        """
        Obtiene el proveedor actual
        
        Returns:
            ProviderConfig: Configuración del proveedor actual
        """
        return self.current_provider
    
    def list_providers(self) -> Dict[str, ProviderConfig]:
        """
        Lista todos los proveedores disponibles
        
        Returns:
            Dict: Diccionario de proveedores disponibles
        """
        return self.available_providers.copy()
    
    def get_provider_info(self, provider_name: str) -> Dict[str, Any]:
        """
        Obtiene información detallada de un proveedor
        
        Args:
            provider_name: Nombre del proveedor
            
        Returns:
            Dict: Información del proveedor
        """
        if provider_name not in self.available_providers:
            raise ValueError(f"Proveedor '{provider_name}' no encontrado")
        
        config = self.available_providers[provider_name]
        
        return {
            "name": config.name,
            "base_url": config.base_url,
            "default_model": config.default_model,
            "api_key_required": config.api_key_env_var,
            "features": {
                "streaming": config.supports_streaming,
                "function_calling": config.supports_function_calling,
            },
            "limits": {
                "max_context_length": config.max_context_length,
            },
            "pricing": config.pricing_per_1k_tokens,
            "description": config.description,
            "api_key_configured": bool(os.getenv(config.api_key_env_var))
        }
    
    def estimate_cost(self, input_tokens: int, output_tokens: int, provider_name: str = None) -> Dict[str, float]:
        """
        Estima el costo de una operación
        
        Args:
            input_tokens: Número de tokens de entrada
            output_tokens: Número de tokens de salida
            provider_name: Nombre del proveedor (usa el actual si no se especifica)
            
        Returns:
            Dict: Estimación de costos
        """
        if provider_name:
            config = self.available_providers.get(provider_name)
        else:
            config = self.current_provider
        
        if not config:
            raise ValueError("No hay proveedor configurado")
        
        input_cost = (input_tokens / 1000) * config.pricing_per_1k_tokens["input"]
        output_cost = (output_tokens / 1000) * config.pricing_per_1k_tokens["output"]
        total_cost = input_cost + output_cost
        
        return {
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "input_cost_usd": round(input_cost, 6),
            "output_cost_usd": round(output_cost, 6),
            "total_cost_usd": round(total_cost, 6),
            "provider": config.name
        }


# Instancia global del gestor de proveedores
provider_manager = ProviderManager()


def setup_provider(provider_name: str) -> ProviderConfig:
    """
    Función de conveniencia para configurar un proveedor
    
    Args:
        provider_name: Nombre del proveedor a configurar
        
    Returns:
        ProviderConfig: Configuración del proveedor
    """
    return provider_manager.set_provider(provider_name)


def get_current_provider() -> Optional[ProviderConfig]:
    """
    Función de conveniencia para obtener el proveedor actual
    
    Returns:
        ProviderConfig: Configuración del proveedor actual
    """
    return provider_manager.get_current_provider()


# Configuración recomendada por tipo de tarea
TASK_RECOMMENDATIONS = {
    "general_chat": ["deepseek", "openai", "claude"],
    "code_generation": ["deepseek-coder", "deepseek", "openai"],
    "code_review": ["deepseek-coder", "deepseek", "openai"],
    "creative_writing": ["claude", "openai", "deepseek"],
    "data_analysis": ["openai", "deepseek", "claude"],
    "translations": ["openai", "claude", "deepseek"],
    "local_development": ["ollama"],
    "budget_conscious": ["together", "deepseek", "openrouter"]
}


def get_recommended_providers(task_type: str) -> list:
    """
    Obtiene proveedores recomendados para un tipo de tarea
    
    Args:
        task_type: Tipo de tarea
        
    Returns:
        list: Lista de proveedores recomendados
    """
    return TASK_RECOMMENDATIONS.get(task_type, ["deepseek", "openai"])


if __name__ == "__main__":
    print("🔧 Gestor de Proveedores de IA\n")
    
    # Listar proveedores disponibles
    print("Proveedores disponibles:")
    for name, config in provider_manager.list_providers().items():
        print(f"  {name}: {config.description}")
    
    print("\n" + "="*50)
    
    # Ejemplo de configuración de DeepSeek
    print("\n📋 Configurando DeepSeek...")
    try:
        config = setup_provider("deepseek")
        
        # Mostrar información detallada
        info = provider_manager.get_provider_info("deepseek")
        print(f"\nInformación detallada:")
        print(f"  API Key configurada: {info['api_key_configured']}")
        print(f"  Streaming soportado: {info['features']['streaming']}")
        print(f"  Function calling: {info['features']['function_calling']}")
        print(f"  Costo por 1K tokens: ${info['pricing']['input']} input, ${info['pricing']['output']} output")
        
        # Estimación de costo
        cost = provider_manager.estimate_cost(1000, 500)
        print(f"\nEjemplo de costo (1000 tokens input, 500 output): ${cost['total_cost_usd']}")
        
    except Exception as e:
        print(f"Error: {e}")
    
    print("\n🎯 Recomendaciones por tarea:")
    for task, providers in TASK_RECOMMENDATIONS.items():
        print(f"  {task}: {', '.join(providers)}")