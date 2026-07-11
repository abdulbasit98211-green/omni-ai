"""
agents/router.py — intent classifier for smart auto-routing.

Given the user's latest message text plus flags for attached documents/images,
classifies the intent and returns the best frontend model slug from MODEL_MAP.

Strategy:
1. Fast LLM call (gpt-4o-mini) returning strict JSON {"model": "...", "reason": "..."}.
2. Keyword-heuristic fallback if the LLM call fails or returns invalid JSON.
"""

import json
import logging
from typing import Tuple

from agents.openrouter_agent import client, MODEL_MAP

logger = logging.getLogger(__name__)

# Intent → slug mapping (ordered by specificity)
_INTENT_SLUG: dict[str, str] = {
    "code":      "claude",   # Claude excels at code + reasoning
    "reasoning": "claude",
    "math":      "claude",
    "research":  "grok",     # Grok has real-time web knowledge
    "realtime":  "grok",
    "news":      "grok",
    "image":     "gemini",   # Gemini is the vision model here
    "vision":    "gemini",
    "longdoc":   "kimi",     # Kimi K2 has a 1M-token context window
    "document":  "kimi",
    "general":   "chatgpt",  # cheap, fast default
}

# Keyword → intent (fallback heuristic)
_KEYWORD_INTENT: list[Tuple[list[str], str]] = [
    (["code", "function", "class", "debug", "error", "python", "javascript", "typescript",
      "sql", "algorithm", "script", "program", "implement", "refactor"], "code"),
    (["reason", "logic", "why", "explain", "analyze", "compare", "pros", "cons",
      "think", "argument", "evaluate", "deduce"], "reasoning"),
    (["math", "calculate", "equation", "integral", "derivative", "statistics",
      "probability", "formula", "solve"], "math"),
    (["latest", "today", "news", "current", "recent", "update", "live", "now",
      "breaking", "2024", "2025", "2026"], "research"),
    (["image", "photo", "picture", "screenshot", "diagram", "chart", "visual",
      "describe this", "what do you see"], "image"),
    (["pdf", "document", "file", "page", "chapter", "summarize the document",
      "in this document", "attached file", "the report"], "longdoc"),
]

_CLASSIFIER_SYSTEM = """You are a routing classifier. Given a user message, determine the best AI model to handle it.
Respond ONLY with valid JSON in this exact shape: {"model": "<slug>", "reason": "<one short sentence>"}

Available slugs and when to use them:
- "claude"  → code, debugging, logical reasoning, math
- "grok"    → real-time info, current news, recent events
- "gemini"  → image/vision understanding
- "kimi"    → very long documents, multi-page PDFs
- "chatgpt" → general conversation, writing, brainstorming
"""


def _keyword_fallback(text: str, has_doc: bool, has_image: bool) -> Tuple[str, str]:
    """Pure heuristic classifier that never fails."""
    if has_image:
        return "gemini", "Image detected — routing to Gemini for vision."
    if has_doc:
        return "kimi", "Document attached — routing to Kimi for long-context reading."

    lower = text.lower()
    for keywords, intent in _KEYWORD_INTENT:
        if any(kw in lower for kw in keywords):
            slug = _INTENT_SLUG.get(intent, "chatgpt")
            return slug, f"Detected intent '{intent}' — routing to {slug}."

    return "chatgpt", "General query — routing to ChatGPT."


async def classify(
    message: str,
    has_doc: bool = False,
    has_image: bool = False,
) -> Tuple[str, str]:
    """
    Returns (slug, reason) for the best model to handle this message.
    Falls back to keyword heuristic if LLM call fails or returns bad JSON.
    """
    if client is None:
        logger.warning("Router: no OpenRouter client — using keyword fallback.")
        return _keyword_fallback(message, has_doc, has_image)

    try:
        response = await client.chat.completions.create(
            model="openai/gpt-4o-mini",
            messages=[
                {"role": "system", "content": _CLASSIFIER_SYSTEM},
                {"role": "user", "content": message[:1000]},  # trim to keep it cheap
            ],
            temperature=0.0,
            max_tokens=80,
            extra_headers={"HTTP-Referer": "http://localhost:3000", "X-Title": "OmniAI"},
        )
        raw = response.choices[0].message.content.strip()
        data = json.loads(raw)
        slug = data.get("model", "").strip()
        reason = data.get("reason", "").strip()

        if slug not in MODEL_MAP:
            raise ValueError(f"Unknown slug from classifier: {slug!r}")

        logger.info("Router classified: slug=%s reason=%r", slug, reason)
        return slug, reason

    except Exception as exc:
        logger.warning("Router classifier failed (%s) — using keyword fallback.", exc)
        return _keyword_fallback(message, has_doc, has_image)
