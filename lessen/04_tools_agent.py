"""Les 04: Tools en de agent-lus (het ReAct-patroon).

Kernideeën
- @tool maakt van een Python-functie een tool. Naam, parameters en docstring
  worden de beschrijving die het model ziet.
- model.bind_tools(tools): het model weet nu welke tools het kan aanvragen.
- ToolNode voert de aangevraagde tools uit en zet de resultaten als
  ToolMessage in de state.
- tools_condition: een kant-en-klare router -> "tools" als het model een tool
  wil gebruiken, anders END.
- De edge tools -> agent sluit de lus: het model ziet het resultaat en beslist
  opnieuw. Dat is een agent.

Vereist: OPENROUTER_API_KEY in .env
Uitvoeren: uv run lessen/04_tools_agent.py
"""

from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from langgraph_leren.model import get_model


@tool
def vermenigvuldig(a: float, b: float) -> float:
    """Vermenigvuldig twee getallen."""
    return a * b


@tool
def weer_in(stad: str) -> str:
    """Geef het (verzonnen) weer in een stad."""
    return f"In {stad} is het 14 graden en bewolkt."


tools = [vermenigvuldig, weer_in]
model_met_tools = get_model().bind_tools(tools)


def agent(state: MessagesState) -> dict:
    return {"messages": [model_met_tools.invoke(state["messages"])]}


builder = StateGraph(MessagesState)
builder.add_node("agent", agent)
builder.add_node("tools", ToolNode(tools))
builder.add_edge(START, "agent")
builder.add_conditional_edges("agent", tools_condition)
builder.add_edge("tools", "agent")
graph = builder.compile()

if __name__ == "__main__":
    vraag = "Hoe is het weer in Gent? En wat is 23,5 keer 17?"
    resultaat = graph.invoke({"messages": [HumanMessage(vraag)]})
    # pretty_print toont elke stap: vraag -> tool-aanvragen -> tool-resultaten -> antwoord
    for bericht in resultaat["messages"]:
        bericht.pretty_print()

# Probeer zelf: voeg een eigen tool toe (bv. een omrekening van euro naar dollar)
# en stel een vraag die hem nodig heeft.
