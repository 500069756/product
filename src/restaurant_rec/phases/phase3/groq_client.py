from __future__ import annotations

from typing import Any

from groq import Groq

from restaurant_rec.config import LlmConfig
from restaurant_rec.phases.phase3.env_load import groq_api_key


def get_client() -> Groq:
    key = groq_api_key()
    if not key:
        raise RuntimeError(
            "Missing API key: set GROQ_API_KEY (or XAI_API_KEY) in .env or .evn at project root."
        )
    return Groq(api_key=key)


def chat_completion(
    messages: list[dict[str, str]],
    *,
    llm: LlmConfig | None = None,
    max_tokens: int | None = None,
) -> str:
    cfg = llm or LlmConfig()
    client = get_client()
    resp = client.chat.completions.create(
        model=cfg.model,
        messages=messages,
        temperature=cfg.temperature,
        max_tokens=max_tokens or cfg.max_tokens,
    )
    choice = resp.choices[0]
    if not choice.message or not choice.message.content:
        return ""
    return choice.message.content.strip()
