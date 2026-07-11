"""
agents/rag.py — Phase 3: vector retrieval from document_chunks.

retrieve() embeds the query, runs a pgvector cosine-similarity search
scoped to (user_id, session_id), and returns the top-K chunk texts.
"""

import logging
from typing import List
from core.database import get_db
from agents.embedder import embed_query

logger = logging.getLogger(__name__)

TOP_K = 5


async def retrieve(
    query: str,
    session_id: str,
    user_id: str,
    top_k: int = TOP_K,
) -> List[str]:
    """
    Embed *query* and fetch the top_k most similar chunks for the given
    user_id + session_id.  Returns [] if embeddings are unavailable or the
    table has no rows yet.
    """
    try:
        query_vec = await embed_query(query)
    except RuntimeError as exc:
        logger.warning("RAG disabled (embed_query failed): %s", exc)
        return []

    vec_str = "[" + ",".join(str(v) for v in query_vec) + "]"

    try:
        with get_db() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT chunk_text
                    FROM document_chunks
                    WHERE user_id = %s AND session_id = %s
                      AND embedding IS NOT NULL
                    ORDER BY embedding <-> %s::vector
                    LIMIT %s
                    """,
                    (user_id, session_id, vec_str, top_k),
                )
                rows = cursor.fetchall()
        return [row["chunk_text"] for row in rows]
    except Exception as exc:
        logger.warning("RAG retrieval failed: %s", exc)
        return []
