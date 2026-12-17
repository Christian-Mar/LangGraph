import operator
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    naam: str
    logboek: Annotated[list[str], operator.add]


def begroet(state: State) -> dict:
    # GEWIJZIGD: begroet geeft nu ook "naam" terug. Omdat "naam" geen reducer heeft,
    # vervangt "Dr. Christian" de oude waarde voor alle volgende nodes.
    # De begroeting zelf gebruikt nog de OUDE naam: deze node leest de state
    # zoals hij binnenkwam, zijn eigen update wordt pas na afloop verwerkt.
    return {"naam": "Dr. " + state["naam"], "logboek": [f"Hallo {state['naam']}!"]}


def tel_letters(state: State) -> dict:
    aantal = sum(teken.isalpha() for teken in state["naam"])
    return {"logboek": [f"Je naam heeft {aantal} letters."]}


def maak_hoofdletters(state: State) -> dict:
    return {"naam": state["naam"].upper(), "logboek": ["Naam omgezet naar hoofdletters."]}


def sluit_af(state: State) -> dict:
    return {"logboek": [f"Tot ziens, {state['naam']}."]}


builder = StateGraph(State)
builder.add_node("begroet", begroet)
builder.add_node("tel_letters", tel_letters)
builder.add_node("maak_hoofdletters", maak_hoofdletters)
builder.add_node("sluit_af", sluit_af)

builder.add_edge(START, "begroet")
builder.add_edge("begroet", "tel_letters")
builder.add_edge("tel_letters", "maak_hoofdletters")
builder.add_edge("maak_hoofdletters", "sluit_af")
builder.add_edge("sluit_af", END)

graph = builder.compile()


if __name__ == "__main__":
    begin_state = {"naam": "Christian", "logboek": []}

    stap = 0
    for mode, gegevens in graph.stream(begin_state, stream_mode=["updates", "values"]):
        if mode == "updates":
            stap += 1
            for node_naam, update in gegevens.items():
                print(f"\nStap {stap}: node '{node_naam}' wordt uitgevoerd")
                print(f"  geeft terug (update): {update}")
        else:
            label = "  state daarna        :" if stap else "START, begin-state     :"
            print(f"{label} {gegevens}")

    print("\nEND: de graph is klaar. De laatste state hierboven is het resultaat.")
    print("Tip: zie hoe 'naam' vervangen wordt, maar 'logboek' telkens langer wordt.")
