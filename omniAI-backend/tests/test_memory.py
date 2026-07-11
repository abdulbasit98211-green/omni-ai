"""
tests/test_memory.py — Phase 4: rolling conversation summarizer tests.
"""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from agents.memory import SUMMARY_THRESHOLD, KEEP_RECENT, summarize_if_needed


@pytest.mark.asyncio
async def test_summarize_under_threshold():
    # Less than or equal to threshold messages — should return None immediately
    messages = [{"role": "user", "content": "hi"}] * SUMMARY_THRESHOLD
    result = await summarize_if_needed("sess-1", "user-1", messages)
    assert result is None


@pytest.mark.asyncio
async def test_summarize_over_threshold(mock_cursor):
    messages = [{"role": "user", "content": f"msg {i}"} for i in range(SUMMARY_THRESHOLD + 5)]

    fake_summary = "This is a fake summary."

    class MockMessage:
        content = fake_summary

    class MockChoice:
        message = MockMessage()

    class MockCompletion:
        choices = [MockChoice()]

    mock_client = MagicMock()
    mock_client.chat.completions.create = AsyncMock(return_value=MockCompletion())

    with patch("agents.openrouter_agent.client", mock_client):
        result = await summarize_if_needed("sess-1", "user-1", messages)

    assert result == fake_summary

    # Verify DB update was executed
    update_calls = [
        call for call in mock_cursor.execute.call_args_list
        if call.args and "UPDATE sessions SET summary" in str(call.args[0])
    ]
    assert update_calls, "Expected an UPDATE sessions call"
    params = update_calls[0].args[1]
    assert params[0] == fake_summary
    assert params[1] == "sess-1"
    assert params[2] == "user-1"


@pytest.mark.asyncio
async def test_summarize_client_none():
    messages = [{"role": "user", "content": f"msg {i}"} for i in range(SUMMARY_THRESHOLD + 2)]
    with patch("agents.openrouter_agent.client", None):
        result = await summarize_if_needed("sess", "user", messages)
    assert result is None
