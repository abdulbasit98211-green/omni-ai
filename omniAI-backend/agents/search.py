"""
agents/search.py — Phase 4: Tavily web-search wrapper.

search(query) calls the Tavily API and returns a list of
{ title, url, snippet } dicts ready to inject into context.

Requires TAVILY_API_KEY in the environment.  Raises RuntimeError if the key
is missing so callers can catch it and disable search gracefully.
"""

import logging
import os
import httpx
from typing import List, Dict

logger = logging.getLogger(__name__)

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")
TAVILY_URL = "https://api.tavily.com/search"
MAX_RESULTS = 5


async def search(query: str, max_results: int = MAX_RESULTS) -> List[Dict]:
    """
    Call the Tavily Search API and return up to *max_results* results as
    [{ "title": ..., "url": ..., "snippet": ... }, ...].

    Raises RuntimeError if TAVILY_API_KEY is not set.
    """
    if not TAVILY_API_KEY:
        raise RuntimeError("TAVILY_API_KEY is not set — web search disabled.")

    payload = {
        "api_key": TAVILY_API_KEY,
        "query": query,
        "max_results": max_results,
        "search_depth": "basic",
        "include_answer": False,
        "include_raw_content": False,
    }

    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.post(TAVILY_URL, json=payload)
        response.raise_for_status()
        data = response.json()

    results = []
    for item in data.get("results", [])[:max_results]:
        results.append({
            "title":   item.get("title", ""),
            "url":     item.get("url", ""),
            "snippet": item.get("content", "")[:400],  # cap snippet length
        })

    logger.info("Tavily search for %r returned %d results.", query, len(results))
    return results
