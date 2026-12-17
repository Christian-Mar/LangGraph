"""Les 06: Human-in-the-loop met interrupt().

Kernideeën
- interrupt(waarde) pauzeert de graph midden in een node en geeft `waarde`
  terug aan de aanroeper. Daarvoor is een checkpointer verplicht.
- Hervatten doe je met graph.invoke(Command(resume=antwoord), config).
  De node start opnieuw en interrupt() geeft dan `antwoord` terug.
- Command(goto=...) laat een node zelf kiezen waar het naartoe gaat.

Vereist: OPENROUTER_API_KEY in .env
Uitvoeren: uv run lessen/06_human_in_the_loop.py
"""

from typing import Literal, TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

from langgraph_leren.model import get_model

model = get_model()


class State(TypedDict):
    onderwerp: str
    concept: str


def schrijf_concept(state: State) -> dict:
    vraag = f"Schrijf een korte, vriendelijke e-mail van max. 4 zinnen over: {state['onderwerp']}"
    return {"concept": model.invoke(vraag).text}


def menselijke_review(state: State) -> Command[Literal["verstuur", "schrijf_concept"]]:
    beslissing = interrupt({"concept": state["concept"], "vraag": "Goedkeuren? (ja/nee)"})
    if beslissing == "ja":
        return Command(goto="verstuur")
    return Command(goto="schrijf_concept")  # opnieuw laten schrijven


def verstuur(state: State) -> dict:
    print("\n(Hier zou de e-mail echt verstuurd worden.)")
    return {}


builder = StateGraph(State)
builder.add_node("schrijf_concept", schrijf_concept)
builder.add_node("menselijke_review", menselijke_review)
builder.add_node("verstuur", verstuur)
builder.add_edge(START, "schrijf_concept")
builder.add_edge("schrijf_concept", "menselijke_review")
builder.add_edge("verstuur", END)
graph = builder.compile(checkpointer=InMemorySaver())

if __name__ == "__main__":
    config = {"configurable": {"thread_id": "email-1"}}
    resultaat = graph.invoke({"onderwerp": "het teamuitje van vrijdag"}, config)

    while "__interrupt__" in resultaat:
        info = resultaat["__interrupt__"][0].value
        print("\n--- CONCEPT ---\n" + info["concept"] + "\n---------------")
        antwoord = input(info["vraag"] + " ").strip().lower()
        resultaat = graph.invoke(Command(resume=antwoord), config)

    print("Klaar.")
