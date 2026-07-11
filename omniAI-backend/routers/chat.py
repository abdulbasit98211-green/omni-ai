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
        result, routed_model, route_reason = await route(payload, user_id=user_id)

        if payload.stream:
            async def generate():
                # Phase 1: emit route_info as the first SSE event so the UI
                # can show a "Routed to Claude — reasoning task" badge
                if routed_model:
                    yield f"data: {json.dumps({'event': 'route_info', 'model': routed_model, 'reason': route_reason})}\n\n"

                async for chunk in result:
                    yield f"data: {json.dumps({'content': chunk})}\n\n"

            return StreamingResponse(generate(), media_type="text/event-stream")

        return ChatResponse(
            content=result,
            model=routed_model or payload.model,
            routed_model=routed_model,
            route_reason=route_reason,
        )

    except Exception:
        logger.exception(
            "Unhandled error in POST /api/chat (model=%s, user=%s)", payload.model, user_id
        )
        return JSONResponse(status_code=500, content={"error": "Internal server error"})
