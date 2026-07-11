"""
tests/test_search.py — Phase 4 web search tool tests.
"""

import pytest
from unittest.mock import AsyncMock, patch
import httpx


@pytest.mark.asyncio
async def test_search_success():
    mock_tavily_response = {
        "results": [
            {"title": "Result 1", "url": "http://example.com/1", "content": "Snippet 1"},
            {"title": "Result 2", "url": "http://example.com/2", "content": "Snippet 2"},
        ]
    }

    class MockResponse:
        def __init__(self):
            pass
        def raise_for_status(self):
            pass
        def json(self):
            return mock_tavily_response

    mock_post = AsyncMock(return_value=MockResponse())

    with patch("agents.search.TAVILY_API_KEY", "fake_key"):
        with patch("httpx.AsyncClient.post", mock_post):
            from agents.search import search
            results = await search("test query")

    assert len(results) == 2
    assert results[0]["title"] == "Result 1"
    assert results[0]["snippet"] == "Snippet 1"


@pytest.mark.asyncio
async def test_search_no_key_raises():
    with patch("agents.search.TAVILY_API_KEY", ""):
        from agents.search import search
        with pytest.raises(RuntimeError, match="TAVILY_API_KEY"):
            await search("query")
