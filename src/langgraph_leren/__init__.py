"""LangGraph leren: gedeelde code voor de lessen in de map `lessen/`."""

LESSEN = """\
LangGraph leerpad (start elke les met: uv run lessen/<bestand>)

  01_state_en_nodes.py       State, nodes en edges (zonder LLM)
  02_conditionele_edges.py   Routeren en lussen (zonder LLM)
  03_eerste_llm_node.py      Claude aanroepen vanuit een node
  04_tools_agent.py          Tools + de agent-lus (ReAct)
  05_geheugen.py             Checkpointer en threads: een chat met geheugen
  06_human_in_the_loop.py    interrupt() en Command(resume=...)
  07_streaming.py            Updates en tokens streamen

Daarna: bouw verder in src/langgraph_leren/agent.py en open hem
in LangGraph Studio met: uv run langgraph dev
"""


def main() -> None:
    print(LESSEN)
