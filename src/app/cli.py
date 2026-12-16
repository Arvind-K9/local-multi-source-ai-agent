import uuid
from src.agent.graph import build_agent

def main():
    print("Initializing Qwen 3.6 Multi-Source Agent...")
    agent = build_agent()
    config = {"configurable": {"thread_id": str(uuid.uuid4())}}
    print("Ready! Type 'exit' or 'quit' to stop.\n")

    while True:
        try:
            user_input = input("You: ").strip()
            if not user_input:
                continue
            if user_input.lower() in ["exit", "quit"]:
                break

            print("\nAgent is thinking & checking tools...")
            response = agent.invoke(
                {"messages": [("user", user_input)]},
                config=config
            )
            print(f"\nAssistant:\n{response['messages'][-1].content}\n")
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"\nError: {e}\n")

if __name__ == "__main__":
    main()
