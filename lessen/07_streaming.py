"""Les 07: Streaming.

Kernideeën
- graph.stream(..., stream_mode="updates"): na elke node krijg je wat die node
  aan de state veranderde. Handig om de stappen van een agent te volgen.
- stream_mode="messages": de tokens van het model, zodra ze binnenkomen.
  Elk item is (bericht_stukje, metadata); metadata["langgraph_node"] zegt
  uit welke node het komt.
- Je kunt meerdere modes tegelijk vragen: stream_mode=["updates", "messages"].

Vereist: OPENROUTER_API_KEY in .env
Uitvoeren: uv run lessen/07_streaming.py
"""

from langchain_core.messages import HumanMessage

from langgraph_leren.agent import build_graph

graph = build_graph()
invoer = {"messages": [HumanMessage("Hoe laat is het? En wat is 365 * 24?")]}

if __name__ == "__main__":
    print("=== stream_mode='updates': één item per afgewerkte node ===")
    for update in graph.stream(invoer, stream_mode="updates"):
        for node, wijziging in update.items():
            laatste = wijziging["messages"][-1]
            tools = [c["name"] for c in getattr(laatste, "tool_calls", [])]
            print(f"[{node}] {type(laatste).__name__}" + (f" -> wil tools: {tools}" if tools else ""))

    print("\n=== stream_mode='messages': tokens van de agent-node ===")
    for stukje, metadata in graph.stream(invoer, stream_mode="messages"):
        if metadata["langgraph_node"] == "agent" and stukje.text:
            print(stukje.text, end="", flush=True)
    print()
