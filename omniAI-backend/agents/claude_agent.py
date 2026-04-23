import anthropic
from core.config import ANTHROPIC_API_KEY
from typing import List

client = anthropic.AsyncAnthropic(api_key=ANTHROPIC_API_KEY)

async def run(messages: List[dict]) -> str:
    response = await client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        messages=[m.dict() for m in messages],
    )
    return response.content[0].text
