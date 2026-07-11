"""
agents/orchestrator.py — dispatches chat requests to the right model.

Phase 1: when request.model == "auto" or request.auto_routing is True,
         calls the intent router first, then overrides the model slug.
Phase 3: when request.session_id is set, retrieves relevant document chunks
         from pgvector and prepends them as context.
Phase 4: when request.use_search is True (or router picks research intent),
         calls the Tavily search agent and prepends results.

Returns (result, routed_model, route_reason) so the chat router can embed
routing metadata in the response / SSE stream.
"""

import logging
from typing import Union, AsyncGenerator, Tuple, Optional, List

from agents.openrouter_agent import run, run_stream
from agents.router import classify
from models.schemas import ChatRequest, ChatMessage

logger = logging.getLogger(__name__)


def _extract_query(request: ChatRequest) -> str:
    """Pull the latest user text from the message list."""
    last_user = next(
        (m for m in reversed(request.messages) if m.role == "user"), None
    )
    if not last_user:
        return ""
    content = last_user.content
    if isinstance(content, list):
        return " ".join(c.get("text", "") for c in content if isinstance(c, dict))
    return str(content)


async def _build_messages(
    request: ChatRequest,
    user_id: Optional[str],
) -> Tuple[List[ChatMessage], bool]:
    """
    Returns (augmented_messages, use_search_flag).

    Augmentation order:
      1. Phase 4 memory summary (prepended as system message)
      2. Phase 3 RAG context  (prepended as system message)
      3. Phase 4 search results (prepended as system message)
      4. Original messages
    """
    extra_system: list[str] = []
    use_search = request.use_search

    # --- Phase 4: memory — load summary from sessions table ---
    if request.session_id and user_id:
        try:
            from core.database import get_db
            with get_db() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(
                        "SELECT summary FROM sessions WHERE id = %s AND user_id = %s",
                        (request.session_id, user_id),
                    )
                    row = cursor.fetchone()
            if row and row.get("summary"):
                extra_system.append(
                    f"[Conversation summary so far]\n{row['summary']}"
                )
        except Exception as exc:
            logger.warning("Failed to load session summary: %s", exc)

    # --- Phase 3: RAG ---
    if request.session_id and user_id:
        try:
            from agents.rag import retrieve
            query = _extract_query(request)
            chunks = await retrieve(query, request.session_id, user_id)
            if chunks:
                context = "\n\n---\n\n".join(chunks)
                extra_system.append(
                    f"[Relevant document context — use this to answer the user]\n\n{context}"
                )
        except Exception as exc:
            logger.warning("RAG retrieval error (non-fatal): %s", exc)

    # --- Phase 4: web search ---
    search_results: list = []
    if use_search:
        try:
            from agents.search import search as web_search
            query = _extract_query(request)
            search_results = await web_search(query)
            if search_results:
                snippets = "\n".join(
                    f"- [{r['title']}]({r['url']}): {r['snippet']}"
                    for r in search_results
                )
                extra_system.append(
                    f"[Web search results — cite sources when relevant]\n\n{snippets}"
                )
        except Exception as exc:
            logger.warning("Web search error (non-fatal): %s", exc)

    # Build augmented messages list
    if extra_system:
        combined = "\n\n".join(extra_system)
        system_msg = ChatMessage(role="system", content=combined)
        augmented = [system_msg, *request.messages]
    else:
        augmented = list(request.messages)

    return augmented, use_search


async def route(
    request: ChatRequest,
    user_id: Optional[str] = None,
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
        last_user = next(
            (m for m in reversed(request.messages) if m.role == "user"), None
        )
        has_image = False
        has_doc = bool(request.session_id)  # Phase 3: if session has docs, hint to kimi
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

        # Phase 4: trigger search for research/realtime intents
        if model_slug in ("grok",) and not request.use_search:
            request = request.model_copy(update={"use_search": True})

        logger.info(
            "Auto-routing: slug=%s reason=%r (original=%r)",
            model_slug, route_reason, request.model,
        )

    # --- Phase 3 + 4: message augmentation ---
    augmented_messages, _ = await _build_messages(request, user_id)

    # Swap original messages for augmented ones
    augmented_request = request.model_copy(update={"messages": augmented_messages})

    # --- Dispatch ---
    if augmented_request.stream:
        result = run_stream(
            model_slug,
            augmented_request.messages,
            temperature=augmented_request.temperature,
            max_tokens=augmented_request.max_tokens,
        )
    else:
        result = await run(
            model_slug,
            augmented_request.messages,
            temperature=augmented_request.temperature,
            max_tokens=augmented_request.max_tokens,
        )

    return result, routed_model, route_reason