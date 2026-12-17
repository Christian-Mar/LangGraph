# LangGraph leren

Een leeromgeving om stap voor stap een AI-agent te bouwen met [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview) en het gratis model GLM 5.3 van Z.ai (`z-ai/glm-5.3:free`, via OpenRouter).

- Python 3.15, beheerd met [uv](https://docs.astral.sh/uv/)
- LangGraph 1.3, langchain-openai (OpenRouter), LangGraph CLI + Studio, pytest

## Opstarten

```bash
uv sync                    # installeert alles in .venv (eenmalig)
# Zet je sleutel in .env:  OPENROUTER_API_KEY=sk-or-...
uv run langgraph-leren     # toont het leerpad
```

Een API-sleutel maak je aan op [OpenRouter](https://openrouter.ai/keys). Les 01, les 02 en de tests werken ook zonder sleutel.

## Leerpad

| Les | Bestand | Wat je leert |
|---|---|---|
| 01 | `lessen/01_state_en_nodes.py` | State, nodes, edges, reducers, stap voor stap volgen met `stream()` |
| 02 | `lessen/02_conditionele_edges.py` | Routeren met conditionele edges, lussen |
| 03 | `lessen/03_eerste_llm_node.py` | `MessagesState` en een LLM aanroepen in een node |
| 04 | `lessen/04_tools_agent.py` | `@tool`, `bind_tools`, `ToolNode`, `tools_condition`: de agent-lus |
| 05 | `lessen/05_geheugen.py` | Checkpointer + `thread_id`: een chat met geheugen |
| 06 | `lessen/06_human_in_the_loop.py` | `interrupt()` en `Command(resume=...)` |
| 07 | `lessen/07_streaming.py` | Stream modes `updates` en `messages` |

Uitvoeren: `uv run lessen/01_state_en_nodes.py`. Onderaan elke les staan oefeningen.

## Structuur

```
lessen/                     de lessen: losse scripts, één concept per bestand
src/langgraph_leren/
  model.py                  één plek om het model te configureren
  agent.py                  jouw eigen agent: hier bouw je verder
tests/test_agent.py         de agent testen met een nepmodel (zonder API)
langgraph.json              configuratie voor LangGraph Studio
.env                        je API-sleutel (staat in .gitignore)
```

## LangGraph Studio

```bash
uv run langgraph dev
```

Dit opent Studio in de browser met de graph uit `src/langgraph_leren/agent.py`. Je ziet de graph, kunt berichten sturen, elke stap inspecteren en vanaf een eerdere stap opnieuw starten. Zet je bestand open in VS Code: Studio laadt wijzigingen automatisch.

## Handige commando's

```bash
uv run pytest              # tests
uv add <pakket>            # een library toevoegen
```

## Over het model

In `model.py` staan twee instellingen die je kunt aanpassen:

- `output_config={"effort": "medium"}`: hoeveel het model nadenkt (`low` tot `max`). Hoger is grondiger maar trager en duurder.
- **Fallbacks**: weigert het model een verzoek, dan probeert de API het automatisch met een ander model. Wil je dat niet, verwijder dan `betas` en `model_kwargs`.
# LangGraph
