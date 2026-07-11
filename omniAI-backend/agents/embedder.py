"""
agents/embedder.py — Phase 3: text chunking + OpenAI embedding.

Uses text-embedding-3-small via the direct OpenAI API (OPENAI_API_KEY).
Falls back gracefully if the key is missing (RAG simply won't work).
"""

import logging
from typing import List, Optional
from openai import AsyncOpenAI
from core.config import OPENAI_API_KEY

logger = logging.getLogger(__name__)

_embed_client: Optional[AsyncOpenAI] = None
if OPENAI_API_KEY:
    _embed_client = AsyncOpenAI(api_key=OPENAI_API_KEY)
else:
    logger.warning("OPENAI_API_KEY not set — document embedding / RAG disabled.")

EMBED_MODEL = "text-embedding-3-small"
CHUNK_TOKENS = 800
OVERLAP_TOKENS = 100
# Rough chars-per-token estimate (avoids pulling in a full tokenizer at runtime)
_CHARS_PER_TOKEN = 4


def chunk_text(text: str, max_tokens: int = CHUNK_TOKENS, overlap: int = OVERLAP_TOKENS) -> List[str]:
    """
    Split *text* into overlapping chunks of approximately *max_tokens* tokens.

    Uses a character-level approximation so there is no tokenizer dependency at
    import time. Each chunk is guaranteed to be non-empty.
    """
    max_chars  = max_tokens  * _CHARS_PER_TOKEN
    step_chars = (max_tokens - overlap) * _CHARS_PER_TOKEN

    if step_chars <= 0:
        step_chars = max_chars  # fallback: no overlap

    chunks: List[str] = []
    start = 0
    while start < len(text):
        end = start + max_chars
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start += step_chars

    return chunks or [text.strip()]  # always return at least one chunk


async def embed_chunks(chunks: List[str]) -> List[List[float]]:
    """
    Embed a list of text chunks with text-embedding-3-small.
    Returns a parallel list of float vectors (1536 dimensions).
    Raises RuntimeError if the OpenAI client is not initialised.
    """
    if _embed_client is None:
        raise RuntimeError("OPENAI_API_KEY is required for document embedding.")

    response = await _embed_client.embeddings.create(
        model=EMBED_MODEL,
        input=chunks,
    )
    # response.data is sorted by index
    return [item.embedding for item in sorted(response.data, key=lambda x: x.index)]


async def embed_query(text: str) -> List[float]:
    """Embed a single query string. Convenience wrapper around embed_chunks."""
    results = await embed_chunks([text])
    return results[0]
