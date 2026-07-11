import logging
import json
from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse, StreamingResponse
from models.schemas import ChatRequest, ChatResponse
from agents.orchestrator import route
from core.auth import require_user
from core.rate_limit import limiter

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/chat")
@limiter.limit("20/minute")
async def chat(request: Request, payload: ChatRequest, user_id: str = Depends(require_user)):
    try:
        result = await route(payload)

        if payload.stream:
            async def generate():
                async for chunk in result:
                    yield f"data: {json.dumps({'content': chunk})}\n\n"

            return StreamingResponse(generate(), media_type="text/event-stream")

        return ChatResponse(content=result, model=payload.model)

    except Exception:
        logger.exception(
            "Unhandled error in POST /api/chat (model=%s, user=%s)", payload.model, user_id
        )
        return JSONResponse(status_code=500, content={"error": "Internal server error"})
