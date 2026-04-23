from agents.openrouter_agent import run, run_stream
from models.schemas import ChatRequest
from typing import Union, AsyncGenerator

async def route(request: ChatRequest) -> Union[str, AsyncGenerator[str, None]]:
    if request.stream:
        return run_stream(
            request.model, 
            request.messages, 
            temperature=request.temperature, 
            max_tokens=request.max_tokens
        )
    return await run(
        request.model, 
        request.messages, 
        temperature=request.temperature, 
        max_tokens=request.max_tokens
    )