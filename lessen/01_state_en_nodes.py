import operator
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    naam: str
    logboek: Annotated[list[str], operator.add]


def begroet(state: State) -> dict:
    return {"logboek": [f"Hallo {state['naam']}!"]}


# NIEUW: telt de letters in de naam en voegt een regel toe aan het logboek.
# Ze geeft alleen "logboek" terug; "naam" blijft dus onveranderd.
def tel_letters(state: State) -> dict:
    aantal = sum(teken.isalpha() for teken in state["naam"])  # telt alleen letters, geen spaties of tekens
    return {"logboek": [f"Je naam heeft {aantal} letters."]}


def maak_hoofdletters(state: State) -> dict:
    return {"naam": state["naam"].upper(), "logboek": ["Naam omgezet naar hoofdletters."]}


def sluit_af(state: State) -> dict:
    return {"logboek": [f"Tot ziens, {state['naam']}."]}


builder = StateGraph(State)
builder.add_node("begroet", begroet)
builder.add_node("tel_letters", tel_letters)  # NIEUW: de node registreren
builder.add_node("maak_hoofdletters", maak_hoofdletters)
builder.add_node("sluit_af", sluit_af)

builder.add_edge(START, "begroet")
builder.add_edge("begroet", "tel_letters")            # GEWIJZIGD: was begroet -> maak_hoofdletters
builder.add_edge("tel_letters", "maak_hoofdletters")  # NIEUW: na tel_letters gaat het verder zoals voorheen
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
