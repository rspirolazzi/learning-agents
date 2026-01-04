from langchain.agents import create_openai_tools_agent, AgentExecutor
from langchain.prompts import ChatPromptTemplate
from tools.retail import query_ventas_db, query_stock_db
def retail(llm):
    prompt = ChatPromptTemplate.from_messages([
        ("system", "Eres un analista de Retail. Usa 'query_ventas_db' para historial y 'query_stock_db' para inventario actual. Responde con un análisis completo."),
        ("human", "{input}"),
        ("placeholder", "{agent_scratchpad}"),
    ])
    tools = [query_ventas_db, query_stock_db]
    agent = create_openai_tools_agent(llm, tools, prompt=prompt)
    agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)
    return agent_executor

