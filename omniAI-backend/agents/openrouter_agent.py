import logging
from openai import AsyncOpenAI
from core.config import OPENROUTER_API_KEY
from typing import List

logger = logging.getLogger(__name__)

client = None
if OPENROUTER_API_KEY:
    client = AsyncOpenAI(
        api_key=OPENROUTER_API_KEY,
        base_url="https://openrouter.ai/api/v1",
    )
else:
    logger.warning("OPENROUTER_API_KEY is not set — OpenRouter agent will not work.")


# Maps frontend brand slugs (from lib/models.ts) to OpenRouter model IDs.
# Verified against https://openrouter.ai/models on 2026-07-11.
MODEL_MAP: dict[str, str] = {
    "chatgpt": "openai/gpt-4o-mini",
    "claude":  "anthropic/claude-3-haiku",           # cheapest Anthropic tier on OpenRouter
    "gemini":  "google/gemini-2.5-flash",            # gemini-2.0-flash-lite-001 was removed; using 2.5-flash
    "grok":    "x-ai/grok-2-1212",                  # real Grok-2 model
    "monica":  "openai/gpt-4o-mini",                # Monica re-routes via GPT-4o-mini
    "kimi":    "moonshotai/kimi-k2",                # Kimi K2 via Moonshot AI
}

_DEFAULT_MODEL = "openai/gpt-4o-mini"


def _resolve_model(model_id: str) -> str:
    model = MODEL_MAP.get(model_id)
    if model is None:
        logger.warning(
            "Unknown model slug %r — falling back to %s", model_id, _DEFAULT_MODEL
        )
        return _DEFAULT_MODEL
    return model


async def run(model_id: str, messages: List, temperature: float = 0.7, max_tokens: int = 2000) -> str:
    if client is None:
        return "Error: OpenRouter client not initialized. Check your OPENROUTER_API_KEY."

    model_name = _resolve_model(model_id)
    logger.info("Chat request: model=%s → %s", model_id, model_name)

    response = await client.chat.completions.create(
        model=model_name,
        messages=[{"role": m.role, "content": m.content} for m in messages],
        temperature=temperature,
        max_tokens=max_tokens,
        extra_headers={
            "HTTP-Referer": "http://localhost:3000",
            "X-Title": "OmniAI",
        },
    )
    return response.choices[0].message.content


async def run_stream(model_id: str, messages: List, temperature: float = 0.7, max_tokens: int = 2000):
    if client is None:
        yield "Error: OpenRouter client not initialized."
        return

    model_name = _resolve_model(model_id)
    logger.info("Stream request: model=%s → %s", model_id, model_name)

    response = await client.chat.completions.create(
        model=model_name,
        messages=[{"role": m.role, "content": m.content} for m in messages],
        temperature=temperature,
        max_tokens=max_tokens,
        stream=True,
        extra_headers={
            "HTTP-Referer": "http://localhost:3000",
            "X-Title": "OmniAI",
        },
    )

    async for chunk in response:
        if chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content
