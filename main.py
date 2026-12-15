"""
DataPilot AI - command-line entry point.

Usage:
    python main.py                       # interactive chat
    python main.py -q "Top 5 cities by number of completed rides"
    python main.py --demo                # runs the original example (API extract)
"""

import argparse

from langchain_core.messages import HumanMessage

DEMO_QUERY = (
    "I want to extract the data from the API endpoint 'https://pokeapi.co/api/v2/pokemon' "
    "and save it to data/extract folder in the csv folder"
)


def ask(data_agent, question: str) -> str:
    """Sends one natural-language request through the router and returns the reply."""
    response = data_agent.invoke(
        {"messages": [HumanMessage(content=question)], "route_response": ""}
    )
    return f"[{response['route_response'].upper()} agent]\n{response['messages'][-1].content}"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="DataPilot AI - ask your database questions or run ETL jobs in plain English."
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument("-q", "--query", help="Run a single request and exit.")
    group.add_argument("--demo", action="store_true", help="Run the built-in example request.")
    args = parser.parse_args()

    # Imported here so `python main.py --help` works without API keys or a database
    from agents.data_agent import data_agent

    if args.query or args.demo:
        print(ask(data_agent, args.query or DEMO_QUERY))
        return

    print("DataPilot AI - type your request, or 'exit' to quit.\n")
    while True:
        try:
            question = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if question.lower() in {"exit", "quit"}:
            break
        if question:
            print(f"\nDataPilot: {ask(data_agent, question)}\n")


if __name__ == "__main__":
    main()
