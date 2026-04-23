from openai import AsyncOpenAI
from core.config import OPENROUTER_API_KEY
from typing import List

client = None
if OPENROUTER_API_KEY:
    client = AsyncOpenAI(
        api_key=OPENROUTER_API_KEY,
        base_url="https://openrouter.ai/api/v1"
    )
else:
    print("WARNING: OPENROUTER_API_KEY is not set. OpenRouter agent will not work.")


MODEL_MAP = {
    "chatgpt": "openai/gpt-4o-mini",
    "claude":  "anthropic/claude-3-haiku",
    "gemini":  "google/gemini-2.0-flash-lite-001",
    "grok":    "meta-llama/llama-3.3-70b-instruct",
    "monica":  "openai/gpt-4o-mini",
}



async def run(model_id: str, messages: List, temperature: float = 0.7, max_tokens: int = 2000) -> str:
    if client is None:
        return "Error: OpenRouter client not initialized. Check your API key."
    
    model_name = MODEL_MAP.get(model_id, "openai/gpt-4o")
    response = await client.chat.completions.create(
        model=model_name,
        messages=[{"role": m.role, "content": m.content} for m in messages],
        temperature=temperature,
        max_tokens=max_tokens,
        extra_headers={
            "HTTP-Referer": "http://localhost:3000",
            "X-Title": "OmniAI"
        }
    )
    return response.choices[0].message.content

async def run_stream(model_id: str, messages: List, temperature: float = 0.7, max_tokens: int = 2000):
    if client is None:
        yield "Error: OpenRouter client not initialized."
        return
        
    model_name = MODEL_MAP.get(model_id, "openai/gpt-4o")
    response = await client.chat.completions.create(
        model=model_name,
        messages=[{"role": m.role, "content": m.content} for m in messages],
        temperature=temperature,
        max_tokens=max_tokens,
        stream=True,
        extra_headers={
            "HTTP-Referer": "http://localhost:3000",
            "X-Title": "OmniAI"
        }
    )
    
    async for chunk in response:
        if chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content