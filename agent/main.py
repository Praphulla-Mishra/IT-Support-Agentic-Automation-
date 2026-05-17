import sys
from executor import agent_loop
from llm_engine import call_llm


def run_agent(user_prompt: str):
    print(f"--- Received Request: '{user_prompt}' ---")
    print("\nRunning agentic loop with LLM reasoning...")
    agent_loop(user_prompt, call_llm)
    print("\nTask Completed (agentic loop).")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        request = sys.argv[1]
    else:
        request = "Create a new user"

    run_agent(request)