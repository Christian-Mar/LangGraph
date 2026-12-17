"""Les 01: State, nodes en edges. Geen LLM nodig.

Kernideeën
- State:  een TypedDict die door de hele graph reist.
- Node:   een gewone functie die de state krijgt en een *gedeeltelijke update* teruggeeft.
- Edge:   bepaalt welke node daarna komt. START en END zijn het begin en einde.
- Reducer: bepaalt hoe een update wordt samengevoegd. Zonder reducer wordt een
           veld overschreven; met `operator.add` wordt een lijst aangevuld.

Uitvoeren: uv run lessen/01_state_en_nodes.py
"""

import operator
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    naam: str                                   # wordt overschreven
    logboek: Annotated[list[str], operator.add]  # wordt aangevuld (reducer)


def begroet(state: State) -> dict:
    return {"logboek": [f"Hallo {state['naam']}!"]}


def maak_hoofdletters(state: State) -> dict:
    return {"naam": state["naam"].upper(), "logboek": ["Naam omgezet naar hoofdletters."]}


def sluit_af(state: State) -> dict:
    return {"logboek": [f"Tot ziens, {state['naam']}."]}


builder = StateGraph(State)
builder.add_node("begroet", begroet)
builder.add_node("maak_hoofdletters", maak_hoofdletters)
builder.add_node("sluit_af", sluit_af)

builder.add_edge(START, "begroet")
builder.add_edge("begroet", "maak_hoofdletters")
builder.add_edge("maak_hoofdletters", "sluit_af")
builder.add_edge("sluit_af", END)

graph = builder.compile()

if __name__ == "__main__":
    resultaat = graph.invoke({"naam": "Christian", "logboek": []})
    print("Eindstate:", resultaat)
    print("\nDe graph als Mermaid-diagram (plak in https://mermaid.live):\n")
    print(graph.get_graph().draw_mermaid())

# Probeer zelf:
# 1. Haal de reducer weg (alleen `logboek: list[str]`). Wat blijft er over in het logboek?
# 2. Voeg een node toe tussen begroet en maak_hoofdletters.
