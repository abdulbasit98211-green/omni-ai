from google import genai
from core.config import GOOGLE_API_KEY
from typing import List

client = genai.Client(api_key=GOOGLE_API_KEY)

async def run(messages: List) -> str:
    prompt = "\n".join([f"{m.role}: {m.content}" for m in messages])
    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=prompt
    )
    return response.text
