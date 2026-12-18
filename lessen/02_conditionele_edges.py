"""Les 02: Conditionele edges en lussen. Geen LLM nodig.

In les 01 was de route een rechte lijn: elke node had precies één opvolger.
Nu laten we de graph zelf kiezen welke node er volgt, op basis van de state.

Kernideeën
- add_conditional_edges(node, router): een router-functie kijkt naar de state
  en geeft de naam terug van de volgende node (of END).
- Zo maak je keuzes én lussen. Een agent is precies zo'n lus: "nog een tool
  aanroepen of stoppen?".

De graph in deze les is een raadspel: de computer gokt een getal van 1 tot 10
tot hij het doel raadt of 5 pogingen heeft gebruikt.

                 +--------------------+
                 v                    |  (gok fout, nog pogingen over)
    START -> [raad] --- router ---> raad
                          |
                          +--> [gewonnen] -> END    (gok is goed)
                          +--> [opgegeven] -> END   (5 pogingen gebruikt)

Uitvoeren: uv run lessen/02_conditionele_edges.py
"""

# random.randint(a, b) geeft een willekeurig geheel getal van a tot en met b.
import random

# Literal["a", "b"]: een type dat zegt "dit is exact de tekst a of b".
# We gebruiken het hieronder om aan te geven welke nodes de router kan kiezen.
from typing import Literal, TypedDict

from langgraph.graph import END, START, StateGraph


# ---------------------------------------------------------------------------
# 1. STATE
#    Geen reducers hier: elk veld wordt bij een update gewoon overschreven.
#    Dat is precies wat we willen voor een teller en een laatste gok.
# ---------------------------------------------------------------------------
class State(TypedDict):
    doel: int      # het getal dat geraden moet worden (verandert nooit)
    gok: int       # de laatste gok
    pogingen: int  # hoeveel keer er al geraden is


# ---------------------------------------------------------------------------
# 2. NODES
# ---------------------------------------------------------------------------
def raad(state: State) -> dict:
    gok = random.randint(1, 10)
    print(f"  poging {state['pogingen'] + 1}: ik gok {gok}")
    # We geven de teller terug als "oude waarde + 1". Dat kan omdat het veld
    # geen reducer heeft: de node rekent zelf het nieuwe getal uit en
    # overschrijft de oude waarde (zie ook het "briefje" uit les 01).
    return {"gok": gok, "pogingen": state["pogingen"] + 1}


# ---------------------------------------------------------------------------
# 3. DE ROUTER: de nieuwe bouwsteen van deze les.
#    Een router is GEEN node. Hij verandert de state niet en geeft geen update
#    terug. Hij leest alleen de state en antwoordt met de NAAM van de volgende
#    node (een string). Hij draait nadat de node 'raad' klaar is en ziet dus
#    al de bijgewerkte state (de nieuwe gok en de nieuwe teller).
# ---------------------------------------------------------------------------
def router(state: State) -> Literal["raad", "gewonnen", "opgegeven"]:
    """Bepaalt de volgende stap. De Literal-type helpt bij het tekenen van de graph."""
    # De volgorde van de checks telt: eerst kijken we of de gok goed is,
    # pas daarna of de pogingen op zijn. Raadt de 5e poging het goed, dan
    # winnen we dus nog.
    if state["gok"] == state["doel"]:
        return "gewonnen"
    if state["pogingen"] >= 5:
        return "opgegeven"
    return "raad"  # terug naar dezelfde node: een lus


# Twee eindnodes. Ze doen alleen een print en geven een LEGE update terug:
# {} betekent "ik verander niets aan de state".
def gewonnen(state: State) -> dict:
    print(f"Geraden in {state['pogingen']} pogingen!")
    return {}


def opgegeven(state: State) -> dict:
    print(f"Na {state['pogingen']} pogingen gestopt. Het getal was {state['doel']}.")
    return {}


# ---------------------------------------------------------------------------
# 4. DE GRAPH BOUWEN
# ---------------------------------------------------------------------------
builder = StateGraph(State)
builder.add_node("raad", raad)
builder.add_node("gewonnen", gewonnen)
builder.add_node("opgegeven", opgegeven)

# Een gewone edge, zoals in les 01: de graph begint altijd bij 'raad'.
builder.add_edge(START, "raad")

# De conditionele edge: "na 'raad' roep je 'router' aan en ga je naar de node
# waarvan de naam terugkomt". Er staat geen vaste pijl, de router beslist
# tijdens het uitvoeren. Omdat de router "raad" kan teruggeven, ontstaat hier
# een lus: raad -> router -> raad -> router -> ...
builder.add_conditional_edges("raad", router)

# Beide eindnodes gaan gewoon naar END. Zonder deze edges zou de graph niet
# weten hoe hij moet stoppen.
builder.add_edge("gewonnen", END)
builder.add_edge("opgegeven", END)
graph = builder.compile()

if __name__ == "__main__":
    # Het doel is 7. De gok en de teller beginnen op 0; 'raad' vult ze in.
    # De uitvoer verschilt bij elke run, want de gokken zijn willekeurig.
    graph.invoke({"doel": 7, "gok": 0, "pogingen": 0})

    # Het diagram (Mermaid-tekst) van deze graph. Doorgetrokken lijnen zijn
    # gewone edges, stippellijnen zijn de mogelijke keuzes van de router.
    print()
    print(graph.get_graph().draw_mermaid())

# ---------------------------------------------------------------------------
# PROBEER ZELF
# ---------------------------------------------------------------------------
# Probeer zelf: wat gebeurt er als je de limiet van 5 pogingen weghaalt en het
# doel op 11 zet? (Tip: LangGraph stopt na 25 stappen met een GraphRecursionError.)
#
# Uitleg: de computer gokt alleen getallen van 1 tot 10, dus 11 raadt hij nooit.
# Zonder pogingenlimiet blijft de lus eindeloos doorgaan. LangGraph heeft daarom
# een veiligheidsgrens (de "recursion limit", standaard 25 stappen) en stopt dan
# met een foutmelding in plaats van oneindig te draaien.
