"""Les 01: State, nodes en edges. Geen LLM nodig.

Een LangGraph-programma bestaat altijd uit dezelfde vier bouwstenen:

  1. State   - het "geheugen" dat door de graph reist (een TypedDict).
  2. Nodes   - gewone Python-functies die de state lezen en een update teruggeven.
  3. Edges   - de pijlen: welke node komt na welke.
  4. Compile - de bouwtekening omzetten in een uitvoerbare graph.

Deze les bouwt de eenvoudigst mogelijke graph, een rechte lijn:

    START -> begroet -> maak_hoofdletters -> sluit_af -> END

Uitvoeren: uv run lessen/01_state_en_nodes.py
"""

# `operator.add` is de gewone "+"-functie als object: operator.add(a, b) == a + b.
# Voor twee lijsten betekent dat: aan elkaar plakken. We gebruiken hem hieronder als reducer.
import operator

# Annotated: hiermee hang je extra informatie (hier: een reducer) aan een type.
# TypedDict:  een dict waarvan je de sleutels en hun types vastlegt.
from typing import Annotated, TypedDict

# StateGraph: de "bouwer" waarmee je de graph samenstelt.
# START / END: speciale, ingebouwde nodes voor het begin- en eindpunt.
from langgraph.graph import END, START, StateGraph


# ---------------------------------------------------------------------------
# 1. STATE: welke gegevens reizen er door de graph?
# ---------------------------------------------------------------------------
class State(TypedDict):
    # Gewoon veld, ZONDER reducer: als een node een nieuwe waarde teruggeeft,
    # wordt de oude waarde OVERSCHREVEN.
    naam: str

    # Veld MET reducer: Annotated[type, reducer].
    # Geeft een node {"logboek": ["iets"]} terug, dan doet LangGraph:
    #     nieuw_logboek = operator.add(oud_logboek, ["iets"])   ->  oud + nieuw
    # De lijst wordt dus AANGEVULD in plaats van vervangen.
    logboek: Annotated[list[str], operator.add]


# ---------------------------------------------------------------------------
# 2. NODES: gewone functies. Ze krijgen de huidige state binnen en geven een
#    dict terug met ALLEEN de velden die ze willen wijzigen.
# ---------------------------------------------------------------------------
def begroet(state: State) -> dict:
    # We lezen `naam` uit de state, maar wijzigen hem niet.
    # We geven alleen `logboek` terug. Dankzij de reducer komt dit erbij.
    # Let op: altijd een LIJST teruggeven, want de reducer plakt lijsten aan elkaar.
    return {"logboek": [f"Hallo {state['naam']}!"]}


def maak_hoofdletters(state: State) -> dict:
    # Deze node wijzigt TWEE velden:
    # - `naam` heeft geen reducer, dus "Christian" wordt vervangen door "CHRISTIAN".
    # - `logboek` heeft wel een reducer, dus deze regel wordt eraan toegevoegd.
    return {"naam": state["naam"].upper(), "logboek": ["Naam omgezet naar hoofdletters."]}


def sluit_af(state: State) -> dict:
    # Deze node ziet al de NIEUWE naam ("CHRISTIAN"): de vorige node heeft de
    # state aangepast voordat deze node werd uitgevoerd.
    return {"logboek": [f"Tot ziens, {state['naam']}."]}


# ---------------------------------------------------------------------------
# 3. DE GRAPH BOUWEN: nodes registreren en met edges verbinden.
# ---------------------------------------------------------------------------
# De bouwer moet weten welke state-vorm hij gebruikt (en welke reducers).
builder = StateGraph(State)

# add_node("naam", functie): de naam (string) gebruik je straks in de edges.
builder.add_node("begroet", begroet)
builder.add_node("maak_hoofdletters", maak_hoofdletters)
builder.add_node("sluit_af", sluit_af)

# add_edge(van, naar): "na node X komt altijd node Y".
builder.add_edge(START, "begroet")                 # hier begint de graph
builder.add_edge("begroet", "maak_hoofdletters")
builder.add_edge("maak_hoofdletters", "sluit_af")
builder.add_edge("sluit_af", END)                  # hier stopt de graph

# ---------------------------------------------------------------------------
# 4. COMPILE: controleert de structuur (bv. of elke node bereikbaar is) en
#    levert een uitvoerbare graph op met invoke(), stream(), get_graph(), ...
# ---------------------------------------------------------------------------
graph = builder.compile()


# Dit blok draait alleen als je het bestand rechtstreeks uitvoert,
# niet als een ander bestand het importeert.
if __name__ == "__main__":
    begin_state = {"naam": "Christian", "logboek": []}

    # stream() doet hetzelfde als invoke(), maar geeft je tussendoor iets terug,
    # zodat je kunt zien wat er gebeurt. Met twee stream modes krijg je paren
    # (mode, gegevens):
    #   "updates" -> {node_naam: wat die node teruggaf}   (de ruwe update)
    #   "values"  -> de VOLLEDIGE state nadat de update verwerkt is
    #               (het allereerste "values"-item is de begin_state)
    stap = 0
    for mode, gegevens in graph.stream(begin_state, stream_mode=["updates", "values"]):
        if mode == "updates":
            stap += 1
            for node_naam, update in gegevens.items():
                print(f"\nStap {stap}: node '{node_naam}' wordt uitgevoerd")
                print(f"  geeft terug (update): {update}")
        else:  # mode == "values"
            label = "  state daarna        :" if stap else "START, begin-state     :"
            print(f"{label} {gegevens}")

    print("\nEND: de graph is klaar. De laatste state hierboven is het resultaat.")
    print("Tip: zie hoe 'naam' vervangen wordt, maar 'logboek' telkens langer wordt.")

    # Wil je alleen het eindresultaat, zonder tussenstappen? Gebruik dan:
    #     resultaat = graph.invoke(begin_state)


# ---------------------------------------------------------------------------
# PROBEER ZELF
# ---------------------------------------------------------------------------
# 1. Vervang `Annotated[list[str], operator.add]` door gewoon `list[str]`.
#    Voorspel eerst: wat staat er op het einde in het logboek? Voer dan uit.
#    (Antwoord: alleen de laatste regel, want zonder reducer wordt het logboek
#    telkens overschreven.)
# 2. Voeg een node `tel_letters` toe tussen begroet en maak_hoofdletters die
#    "Je naam heeft N letters." aan het logboek toevoegt. Vergeet niet de
#    edges aan te passen.
# 3. Laat begroet ook `naam` teruggeven, bv. "Dr. " + naam. Wat verandert er
#    in de volgende nodes?
