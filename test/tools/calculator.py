from langchain.tools import tool
@tool
def calculator(expression:str)->str:
    """Calculadora simple para evaluar expresiones matemáticas."""
    try:
        return str(eval(expression))
    except Exception as e:
        return f"Error al evaluar la expresión: {str(e)}"