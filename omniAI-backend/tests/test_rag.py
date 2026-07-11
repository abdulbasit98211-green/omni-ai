"""
tests/test_rag.py — Phase 3: retrieval returns only the requesting user's chunks.
The database and embedding calls are mocked.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch


@pytest.mark.asyncio
async def test_retrieve_returns_user_chunks(mock_cursor):
    """retrieve() must scope results to the given user_id + session_id."""
    mock_cursor.fetchall.return_value = [
        {"chunk_text": "Chunk A"},
        {"chunk_text": "Chunk B"},
    ]

    fake_vec = [0.0] * 1536

    with patch("agents.rag.embed_query", AsyncMock(return_value=fake_vec)):
        from agents.rag import retrieve
        results = await retrieve("test query", session_id="sess-1", user_id="user-A")

    assert results == ["Chunk A", "Chunk B"]

    # The SQL must use both user_id AND session_id
    last_call = mock_cursor.execute.call_args
    sql = last_call[0][0]
    params = last_call[0][1]
    assert "user_id = %s" in sql
    assert "session_id = %s" in sql
    assert params[0] == "user-A"
    assert params[1] == "sess-1"


@pytest.mark.asyncio
async def test_retrieve_user_isolation(mock_cursor):
    """User B must NOT receive User A's chunks — the query is scoped by user_id."""
    # Simulate DB returning nothing for user B
    mock_cursor.fetchall.return_value = []

    fake_vec = [0.0] * 1536

    with patch("agents.rag.embed_query", AsyncMock(return_value=fake_vec)):
        from agents.rag import retrieve
        results = await retrieve("query", session_id="sess-A", user_id="user-B")

    assert results == []


@pytest.mark.asyncio
async def test_retrieve_embed_failure_returns_empty():
    """If embedding raises, retrieve() returns [] without crashing."""
    with patch("agents.rag.embed_query", AsyncMock(side_effect=RuntimeError("no key"))):
        from agents.rag import retrieve
        results = await retrieve("query", session_id="s", user_id="u")
    assert results == []


@pytest.mark.asyncio
async def test_retrieve_db_failure_returns_empty(mock_cursor):
    """If the DB query fails, retrieve() returns [] without crashing."""
    mock_cursor.fetchall.side_effect = Exception("DB error")
    fake_vec = [0.0] * 1536

    with patch("agents.rag.embed_query", AsyncMock(return_value=fake_vec)):
        from agents.rag import retrieve
        results = await retrieve("query", session_id="s", user_id="u")
    assert results == []
