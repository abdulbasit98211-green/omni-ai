from openai import AsyncOpenAI
from core.config import XAI_API_KEY
from typing import List

client = AsyncOpenAI(
    api_key=XAI_API_KEY,
    base_url="https://api.x.ai/v1"
)

async def run(messages: List[dict]) -> str:
    response = await client.chat.completions.create(
        model="grok-3",
        messages=[m.dict() for m in messages],
    )
    return response.choices[0].message.content
