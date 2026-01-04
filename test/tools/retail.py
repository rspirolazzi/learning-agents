from langchain.tools import tool

@tool
def query_ventas_db(query:str) -> str:
    """Consulta a la base de datos de ventas y devuelve los resultados en formato JSON."""
    if "top 5 productos" in query.lower():
        return "Resultado SQL :[('Producto A', 150), ('Producto B', 120), ('Producto C', 100), ('Producto D', 90), ('Producto E', 80)]"
    if "total_clientes" in query.lower():
        return "Resultado SQL: 3500"
    return "Simulacion de ventas: Consulta ejecutada con éxito."

@tool
def query_stock_db(query:str) -> str:
    """Consulta a la base de datos de stock y devuelve los resultados en formato JSON."""
    if "producto_a" in query.lower():
        return "Stock_Producto_A: 250 unidades"
    if "producto_b" in query.lower():
        return "Stock_Producto_B: 300 unidades"
    return "Simulacion de stock: Consulta ejecutada con éxito."
