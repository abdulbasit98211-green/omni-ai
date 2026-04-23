from openai import AsyncOpenAI
from core.config import OPENAI_API_KEY
from typing import List

client = AsyncOpenAI(api_key=OPENAI_API_KEY)

async def run(messages: List) -> str:
    response = await client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": messages[-1].content}],
    )
    return response.choices[0].message.content
