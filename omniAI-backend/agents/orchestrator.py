"""
agents/orchestrator.py — dispatches chat requests to the right model.

Phase 1: when request.model == "auto" or request.auto_routing is True,
         calls the intent router first, then overrides the model slug.

Returns a tuple (result, routed_model, route_reason) so the chat router
can embed routing metadata in the response / SSE stream.
"""

import logging
from typing import Union, AsyncGenerator, Tuple, Optional

from agents.openrouter_agent import run, run_stream
from agents.router import classify
from models.schemas import ChatRequest

logger = logging.getLogger(__name__)


async def route(
    request: ChatRequest,
) -> Tuple[Union[str, AsyncGenerator[str, None]], Optional[str], Optional[str]]:
    """
    Returns (result, routed_model, route_reason).

    - routed_model / route_reason are None when no auto-routing was applied.
    - result is either a string (non-streaming) or an async generator (streaming).
    """
    routed_model: Optional[str] = None
    route_reason: Optional[str] = None

    model_slug = request.model

    # --- Phase 1: Auto-routing ---
    if request.model == "auto" or request.auto_routing:
        # Detect doc/image flags from the last user message content
        last_user = next(
            (m for m in reversed(request.messages) if m.role == "user"), None
        )
        has_image = False
        has_doc = False
        if last_user:
            content = last_user.content
            if isinstance(content, list):
                has_image = any(
                    isinstance(c, dict) and c.get("type") == "image_url"
                    for c in content
                )
            text = (
                " ".join(c.get("text", "") for c in content if isinstance(c, dict))
                if isinstance(content, list)
                else str(content)
            )
        else:
            text = ""

        model_slug, route_reason = await classify(text, has_doc=has_doc, has_image=has_image)
        routed_model = model_slug
        logger.info(
            "Auto-routing: slug=%s reason=%r (original model=%r)",
            model_slug, route_reason, request.model,
        )

    # --- Dispatch ---
    if request.stream:
        result = run_stream(
            model_slug,
            request.messages,
            temperature=request.temperature,
            max_tokens=request.max_tokens,
        )
    else:
        result = await run(
            model_slug,
            request.messages,
            temperature=request.temperature,
            max_tokens=request.max_tokens,
        )

    return result, routed_model, route_reason