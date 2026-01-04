from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_core.prompts import ChatPromptTemplate
from tools.calculator import calculator
def math(llm):
    prompt = ChatPromptTemplate.from_messages([
        ("system", "Eres un asistente matemático. **Siempre** usa la herramienta 'calculator' para resolver operaciones numéricas"),
        ("human", "{input}"),
        ("placeholder", "{agent_scratchpad}"),
    ])
    tools = [calculator]
    agent = create_openai_tools_agent(llm, tools, prompt=prompt)
    agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)
    return agent_executor
    