from openai import AsyncOpenAI
from core.config import MONICA_API_KEY
from typing import List

client = AsyncOpenAI(
    api_key=MONICA_API_KEY,
    base_url="https://openapi.monica.im/v1"
)

async def run(messages: List[dict]) -> str:
    response = await client.chat.completions.create(
        model="gpt-4o",
        messages=[m.dict() for m in messages],
    )
    return response.choices[0].message.content
