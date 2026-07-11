"""
tests/test_router.py — unit tests for agents/router.py
All LLM calls are mocked; keyword fallback path is tested directly.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch


# ── helpers ────────────────────────────────────────────────────────────────

def _make_lm_response(slug: str, reason: str):
    """Build a fake OpenAI completion response JSON string."""
    import json
    resp = MagicMock()
    resp.choices = [MagicMock()]
    resp.choices[0].message.content = json.dumps({"model": slug, "reason": reason})
    return resp


# ── keyword fallback (no LLM required) ────────────────────────────────────

@pytest.mark.asyncio
async def test_fallback_code_intent():
    from agents.router import _keyword_fallback
    slug, reason = _keyword_fallback("Write a Python function to sort a list", False, False)
    assert slug == "claude"
    assert "claude" in reason.lower() or "code" in reason.lower()


@pytest.mark.asyncio
async def test_fallback_research_intent():
    from agents.router import _keyword_fallback
    slug, reason = _keyword_fallback("What is the latest news about AI?", False, False)
    assert slug == "grok"


@pytest.mark.asyncio
async def test_fallback_image_flag():
    from agents.router import _keyword_fallback
    slug, reason = _keyword_fallback("Describe this photo", False, True)
    assert slug == "gemini"


@pytest.mark.asyncio
async def test_fallback_doc_flag():
    from agents.router import _keyword_fallback
    slug, reason = _keyword_fallback("Summarize the document", True, False)
    assert slug == "kimi"


@pytest.mark.asyncio
async def test_fallback_general():
    from agents.router import _keyword_fallback
    slug, reason = _keyword_fallback("Tell me a fun fact", False, False)
    assert slug == "chatgpt"


# ── LLM-based classify ─────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_classify_uses_lm_result():
    """When the LLM returns valid JSON, classify() should trust it."""
    mock_response = _make_lm_response("claude", "This is a reasoning task.")
    with patch("agents.router.client") as mock_client:
        mock_client.chat.completions.create = AsyncMock(return_value=mock_response)
        from agents.router import classify
        slug, reason = await classify("Prove that sqrt(2) is irrational")
    assert slug == "claude"
    assert "reasoning" in reason.lower()


@pytest.mark.asyncio
async def test_classify_falls_back_on_bad_json():
    """When the LLM returns garbage, classify() uses the keyword fallback."""
    resp = MagicMock()
    resp.choices = [MagicMock()]
    resp.choices[0].message.content = "NOT JSON AT ALL"
    with patch("agents.router.client") as mock_client:
        mock_client.chat.completions.create = AsyncMock(return_value=resp)
        from agents.router import classify
        slug, reason = await classify("Write a sorting algorithm in Python")
    # Fallback should pick code/claude
    assert slug == "claude"


@pytest.mark.asyncio
async def test_classify_falls_back_on_unknown_slug():
    """When the LLM returns an unrecognised slug, fallback kicks in."""
    bad_resp = _make_lm_response("gpt5-ultra", "future model")
    with patch("agents.router.client") as mock_client:
        mock_client.chat.completions.create = AsyncMock(return_value=bad_resp)
        from agents.router import classify
        slug, reason = await classify("hello world")
    # Fallback → general → chatgpt
    assert slug in ("chatgpt", "claude", "grok", "gemini", "kimi", "monica")


@pytest.mark.asyncio
async def test_classify_falls_back_on_network_error():
    """An exception from the LLM call should not propagate — any valid slug is fine."""
    with patch("agents.router.client") as mock_client:
        mock_client.chat.completions.create = AsyncMock(side_effect=Exception("timeout"))
        from agents.router import classify
        from agents.openrouter_agent import MODEL_MAP
        slug, reason = await classify("What's happening with AI regulation?")
    # Fallback must return a valid slug — the exact one depends on keyword matching
    assert slug in MODEL_MAP, f"Expected a valid model slug, got {slug!r}"
    assert reason  # non-empty reason
