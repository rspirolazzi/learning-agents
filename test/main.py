from dotenv import load_dotenv
import argparse
from openiallm import load_llm
load_dotenv()
if __name__ == "__main__":

    parser = argparse.ArgumentParser(description="Agent Executor CLI")
    parser.add_argument("--agent", type=str, default="math", help="Inicia el agente matematico")
    args = parser.parse_args()

    llm = load_llm()

    agent_executor = None
    if args.agent == "math":
        import agents.math as agent_math
        agent_executor = agent_math.math(llm)
    elif args.agent == "retail":
        import agents.retail as agent_retail
        agent_executor = agent_retail.retail(llm)

    
    if agent_executor is None:
        print("Agente no reconocido. Usa --agent math")
        exit(1)

    while True:
        try:
            user_input = input("Usuario: ")
            print(agent_executor.invoke({"input": user_input}))
        except (KeyboardInterrupt, EOFError):
            print("\nSaliendo...")