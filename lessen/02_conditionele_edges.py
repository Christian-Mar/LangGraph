"""Les 02: Conditionele edges en lussen. Geen LLM nodig.

Kernideeën
- add_conditional_edges(node, router): een router-functie kijkt naar de state
  en geeft de naam terug van de volgende node (of END).
- Zo maak je keuzes én lussen. Een agent is precies zo'n lus: "nog een tool
  aanroepen of stoppen?".

Uitvoeren: uv run lessen/02_conditionele_edges.py
"""

import random
from typing import Literal, TypedDict

from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    doel: int
    gok: int
    pogingen: int


def raad(state: State) -> dict:
    gok = random.randint(1, 10)
    print(f"  poging {state['pogingen'] + 1}: ik gok {gok}")
    return {"gok": gok, "pogingen": state["pogingen"] + 1}


def router(state: State) -> Literal["raad", "gewonnen", "opgegeven"]:
    """Bepaalt de volgende stap. De Literal-type helpt bij het tekenen van de graph."""
    if state["gok"] == state["doel"]:
        return "gewonnen"
    if state["pogingen"] >= 5:
        return "opgegeven"
    return "raad"  # terug naar dezelfde node: een lus


def gewonnen(state: State) -> dict:
    print(f"Geraden in {state['pogingen']} pogingen!")
    return {}


def opgegeven(state: State) -> dict:
    print(f"Na {state['pogingen']} pogingen gestopt. Het getal was {state['doel']}.")
    return {}


builder = StateGraph(State)
builder.add_node("raad", raad)
builder.add_node("gewonnen", gewonnen)
builder.add_node("opgegeven", opgegeven)
builder.add_edge(START, "raad")
builder.add_conditional_edges("raad", router)
builder.add_edge("gewonnen", END)
builder.add_edge("opgegeven", END)
graph = builder.compile()

if __name__ == "__main__":
    graph.invoke({"doel": 7, "gok": 0, "pogingen": 0})
    print()
    print(graph.get_graph().draw_mermaid())

# Probeer zelf: wat gebeurt er als je de limiet van 5 pogingen weghaalt en het
# doel op 11 zet? (Tip: LangGraph stopt na 25 stappen met een GraphRecursionError.)
