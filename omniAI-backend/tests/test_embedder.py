"""
tests/test_embedder.py — Phase 3: chunk boundary and overlap logic.
No real embedding calls; embed_chunks is mocked where needed.
"""

import pytest
from agents.embedder import chunk_text, CHUNK_TOKENS, OVERLAP_TOKENS, _CHARS_PER_TOKEN


# ── chunk_text ─────────────────────────────────────────────────────────────

def test_chunk_empty_text():
    chunks = chunk_text("")
    assert chunks == [""]  # single empty-ish chunk (may be stripped to "")


def test_chunk_short_text_single_chunk():
    text = "Hello world"
    chunks = chunk_text(text, max_tokens=100, overlap=10)
    assert len(chunks) == 1
    assert chunks[0] == text


def test_chunk_long_text_multiple_chunks():
    # Create text clearly longer than one chunk
    word = "word "
    target_chars = CHUNK_TOKENS * _CHARS_PER_TOKEN * 3  # 3x the max chunk size
    text = word * (target_chars // len(word))
    chunks = chunk_text(text)
    assert len(chunks) > 1, "Expected multiple chunks for long text"


def test_chunk_overlap():
    """The end of chunk N should partially overlap with the start of chunk N+1."""
    max_tokens = 10
    overlap = 3
    # Generate text longer than 2 chunks
    text = "a" * (max_tokens * _CHARS_PER_TOKEN * 3)
    chunks = chunk_text(text, max_tokens=max_tokens, overlap=overlap)
    assert len(chunks) >= 2

    overlap_chars = overlap * _CHARS_PER_TOKEN
    # Suffix of chunk 0 should appear at the start of chunk 1
    suffix = chunks[0][-overlap_chars:]
    assert chunks[1].startswith(suffix), "Chunk overlap not respected"


def test_chunk_no_empty_chunks():
    text = "Hello! " * 500
    chunks = chunk_text(text)
    assert all(c.strip() for c in chunks), "All chunks must be non-empty"


@pytest.mark.asyncio
async def test_embed_chunks_calls_openai():
    """embed_chunks delegates to the OpenAI client; verify the call shape."""
    import asyncio
    from unittest.mock import AsyncMock, MagicMock, patch

    fake_embedding = [0.1] * 1536
    mock_response = MagicMock()
    mock_response.data = [MagicMock(embedding=fake_embedding, index=0)]

    with patch("agents.embedder._embed_client") as mock_client:
        mock_client.embeddings.create = AsyncMock(return_value=mock_response)
        from agents.embedder import embed_chunks
        result = await embed_chunks(["test chunk"])

    assert len(result) == 1
    assert result[0] == fake_embedding


@pytest.mark.asyncio
async def test_embed_chunks_no_client_raises():
    from unittest.mock import patch
    with patch("agents.embedder._embed_client", None):
        from agents.embedder import embed_chunks
        with pytest.raises(RuntimeError, match="OPENAI_API_KEY"):
            await embed_chunks(["some text"])
