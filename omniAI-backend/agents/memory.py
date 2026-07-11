"""
agents/memory.py — Phase 4: rolling per-conversation summary.

After a conversation exceeds SUMMARY_THRESHOLD messages, the older turns
are summarized with gpt-4o-mini and the summary is stored in sessions.summary.
On subsequent chats, the orchestrator prepends the summary as a system message
(see orchestrator._build_messages).
"""

import logging
from typing import List, Optional

logger = logging.getLogger(__name__)

SUMMARY_THRESHOLD = 10   # summarize when message count exceeds this
KEEP_RECENT = 4          # keep the last N messages verbatim after summarizing


async def summarize_if_needed(
    session_id: str,
    user_id: str,
    messages: List[dict],   # list of {"role": ..., "content": ...}
) -> Optional[str]:
    """
    If len(messages) > SUMMARY_THRESHOLD, summarize the older messages with
    gpt-4o-mini, persist to sessions.summary, and return the new summary.
    Returns None when no summarization is needed or if it fails.
    """
    if len(messages) <= SUMMARY_THRESHOLD:
        return None

    # Older messages to summarize (exclude the most recent KEEP_RECENT)
    to_summarize = messages[:-KEEP_RECENT]
    transcript = "\n".join(
        f"{m['role'].upper()}: {m['content']}" for m in to_summarize
        if isinstance(m.get("content"), str)
    )
    if not transcript.strip():
        return None

    try:
        from agents.openrouter_agent import client as or_client
        if or_client is None:
            return None

        response = await or_client.chat.completions.create(
            model="openai/gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a summarizer. Given a conversation transcript, "
                        "produce a concise 3-5 sentence summary of what was discussed "
                        "so far. Focus on key facts, decisions, and context the AI "
                        "needs to remember."
                    ),
                },
                {"role": "user", "content": transcript[:6000]},
            ],
            temperature=0.3,
            max_tokens=256,
            extra_headers={"HTTP-Referer": "http://localhost:3000", "X-Title": "OmniAI"},
        )
        summary = response.choices[0].message.content.strip()

        # Persist to DB
        from core.database import get_db
        with get_db() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    "UPDATE sessions SET summary = %s WHERE id = %s AND user_id = %s",
                    (summary, session_id, user_id),
                )
            conn.commit()

        logger.info("Session %s summary updated (%d chars).", session_id, len(summary))
        return summary

    except Exception as exc:
        logger.warning("Memory summarization failed (non-fatal): %s", exc)
        return None
