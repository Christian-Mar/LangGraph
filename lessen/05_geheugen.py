"""Les 05: Geheugen met een checkpointer en threads.

Kernideeën
- Een checkpointer slaat na elke stap de volledige state op.
- Elke conversatie heeft een eigen `thread_id` (in de config). Zelfde
  thread_id = verder praten; nieuwe thread_id = nieuw gesprek.
- InMemorySaver bewaart alles in het geheugen (weg na afsluiten). Voor
  echte toepassingen bestaan er SQLite- en Postgres-checkpointers.
- graph.get_state(config) laat je de opgeslagen state inspecteren.

Vereist: OPENROUTER_API_KEY in .env
Uitvoeren: uv run lessen/05_geheugen.py   (typ 'stop' om te stoppen)
"""

from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import InMemorySaver

from langgraph_leren.agent import build_graph

graph = build_graph(checkpointer=InMemorySaver())
config = {"configurable": {"thread_id": "gesprek-1"}}

if __name__ == "__main__":
    print("Chat met geheugen. Tip: vertel je naam en vraag hem later terug.\n")
    while (tekst := input("Jij: ").strip()).lower() not in {"stop", "exit", "quit"}:
        # We sturen alleen het NIEUWE bericht; de checkpointer levert de geschiedenis.
        resultaat = graph.invoke({"messages": [HumanMessage(tekst)]}, config)
        print(f"Agent: {resultaat['messages'][-1].text}\n")

    state = graph.get_state(config)
    print(f"\nOpgeslagen in thread 'gesprek-1': {len(state.values['messages'])} berichten.")
