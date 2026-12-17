"""Een agent testen zonder API-sleutel: vervang het model door een nepmodel.

Uitvoeren: uv run pytest
"""

from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage, HumanMessage

from langgraph_leren.agent import build_graph


class NepModel(GenericFakeChatModel):
    """Geeft vooraf vastgelegde antwoorden terug en negeert bind_tools."""

    def bind_tools(self, tools, **kwargs):
        return self


def test_agent_roept_tool_aan_en_antwoordt():
    nep = NepModel(
        messages=iter(
            [
                AIMessage("", tool_calls=[{"name": "rekenmachine", "args": {"expressie": "6 * 7"}, "id": "1"}]),
                AIMessage("Het antwoord is 42."),
            ]
        )
    )
    graph = build_graph(model=nep)

    resultaat = graph.invoke({"messages": [HumanMessage("Wat is 6 keer 7?")]})

    tool_resultaat = resultaat["messages"][2]
    assert tool_resultaat.content == "42"
    assert resultaat["messages"][-1].content == "Het antwoord is 42."


def test_rekenmachine_weigert_code():
    from langgraph_leren.agent import rekenmachine

    assert rekenmachine.invoke({"expressie": "__import__('os')"}).startswith("Fout")
