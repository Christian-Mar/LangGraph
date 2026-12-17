"""Eén plek waar het taalmodel wordt geconfigureerd.

Alle lessen halen hun model hier op, zodat je model of instellingen maar op
één plek hoeft te wijzigen.

Het model loopt via OpenRouter (https://openrouter.ai). OpenRouter spreekt
dezelfde API als OpenAI, daarom gebruiken we ChatOpenAI met een andere base_url.
"""

import os

from dotenv import find_dotenv, load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv(find_dotenv(usecwd=True))

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

# Modelnamen op OpenRouter hebben de vorm "aanbieder/model",
# zie https://openrouter.ai/models voor de lijst.
# ":free" = de gratis variant (met lagere limieten op het aantal verzoeken).
MODEL = "z-ai/glm-5.3:free"


def get_model() -> ChatOpenAI:
    """Geef een chatmodel (via OpenRouter) terug dat klaar is voor gebruik in een node."""
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("OPENROUTER_API_KEY ontbreekt: zet hem in je .env-bestand.")

    return ChatOpenAI(
        model=MODEL,
        api_key=api_key,
        base_url=OPENROUTER_BASE_URL,
        max_tokens=16000,
        # Hoeveel denkwerk het model doet: low, medium of high.
        extra_body={"reasoning": {"effort": "medium"}},
    )
