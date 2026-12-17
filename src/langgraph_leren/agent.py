"""Jouw eigen agent: dit is het bestand om verder op te bouwen.

Dezelfde opbouw als les 04, maar herbruikbaar: les 05-07 en LangGraph Studio
(`uv run langgraph dev`) gebruiken de `graph` onderaan dit bestand.
"""

from datetime import datetime

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, SystemMessage
from langchain_core.tools import tool
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from langgraph_leren.model import get_model

SYSTEEMPROMPT = (
    "Je bent een behulpzame assistent die in het Nederlands antwoordt. "
    "Gebruik de beschikbare tools wanneer die je helpen een correct antwoord te geven."
)


# --- Tools: gewone Python-functies; de docstring is de beschrijving voor het model.
@tool
def rekenmachine(expressie: str) -> str:
    """Reken een eenvoudige wiskundige expressie uit, bv. '12 * (3 + 4)'."""
    toegestaan = set("0123456789+-*/(). ")
    if not set(expressie) <= toegestaan:
        return "Fout: alleen cijfers, + - * / ( ) en . zijn toegestaan."
    try:
        return str(eval(expressie, {"__builtins__": {}}, {}))
    except Exception as fout:  # noqa: BLE001 - de fout gaat terug naar het model
        return f"Fout: {fout}"


@tool
def huidige_datum_en_tijd() -> str:
    """Geef de huidige lokale datum en tijd."""
    return datetime.now().strftime("%A %d %B %Y, %H:%M")


TOOLS = [rekenmachine, huidige_datum_en_tijd]


def build_graph(model: BaseChatModel | None = None, checkpointer: BaseCheckpointSaver | None = None):
    """Bouw de agent-graph. Geef een ander model mee om te testen zonder API."""
    model_met_tools = (model or get_model()).bind_tools(TOOLS)

    def agent(state: MessagesState) -> dict:
        antwoord = model_met_tools.invoke([SystemMessage(SYSTEEMPROMPT), *state["messages"]])
        if antwoord.response_metadata.get("stop_reason") == "refusal":
            antwoord = AIMessage("Sorry, op dit verzoek kan ik niet ingaan.")
        return {"messages": [antwoord]}

    builder = StateGraph(MessagesState)
    builder.add_node("agent", agent)
    builder.add_node("tools", ToolNode(TOOLS))
    builder.add_edge(START, "agent")
    # tools_condition: wil het model een tool gebruiken -> "tools", anders -> END
    builder.add_conditional_edges("agent", tools_condition)
    builder.add_edge("tools", "agent")
    return builder.compile(checkpointer=checkpointer)


# LangGraph Studio (`uv run langgraph dev`) laadt deze variabele via langgraph.json.
graph = build_graph()
