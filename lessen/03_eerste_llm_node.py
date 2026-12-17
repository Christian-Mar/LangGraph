"""Les 03: Je eerste LLM-node.

Kernideeën
- MessagesState: een kant-en-klare state met één veld `messages` en een reducer
  die nieuwe berichten toevoegt aan de geschiedenis.
- Een LLM-node is gewoon een node die het model aanroept en het antwoord
  als nieuw bericht teruggeeft.

Vereist: OPENROUTER_API_KEY in .env
Uitvoeren: uv run lessen/03_eerste_llm_node.py
"""

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import END, START, MessagesState, StateGraph

from langgraph_leren.model import get_model

model = get_model()


def chatbot(state: MessagesState) -> dict:
    systeem = SystemMessage("Je antwoordt kort en helder, in het Nederlands.")
    antwoord = model.invoke([systeem, *state["messages"]])
    return {"messages": [antwoord]}


builder = StateGraph(MessagesState)
builder.add_node("chatbot", chatbot)
builder.add_edge(START, "chatbot")
builder.add_edge("chatbot", END)
graph = builder.compile()

if __name__ == "__main__":
    resultaat = graph.invoke({"messages": [HumanMessage("Wat is LangGraph, in twee zinnen?")]})
    for bericht in resultaat["messages"]:
        bericht.pretty_print()

# Let op: deze graph onthoudt niets tussen twee invoke()-aanroepen. Dat lossen
# we op in les 05.
