from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_openai import ChatOpenAI
from langchain.tools import tool
from langchain_core.prompts import ChatPromptTemplate
import os
from dotenv import load_dotenv

load_dotenv()

def load_llm():

    model = os.getenv("MODEL", "deepseek-chat")  # Default to deepseek-chat if not set
    api_key = os.getenv("DEEPSEEK_API_KEY")
    base_url = os.getenv("DEEPSEEK_BASE_URL")

    llm = ChatOpenAI(
        model=model,
        openai_api_key=api_key,
        openai_api_base=base_url,
        temperature=0,
    )
    return llm

@tool
def calculator(expression:str)->str:
    """Calculadora simple para evaluar expresiones matemáticas."""
    try:
        return str(eval(expression))
    except Exception as e:
        return f"Error al evaluar la expresión: {str(e)}"
    
