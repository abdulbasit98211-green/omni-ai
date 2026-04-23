from fastapi import APIRouter
from fastapi.responses import JSONResponse, StreamingResponse
from models.schemas import ChatRequest, ChatResponse
from agents.orchestrator import route
import traceback
import json

router = APIRouter()

@router.post("/chat")
async def chat(request: ChatRequest):
    try:
        result = await route(request)
        
        if request.stream:
            async def generate():
                async for chunk in result:
                    # Send raw text chunk for simplicity, or JSON wrapped in SSE
                    yield f"data: {json.dumps({'content': chunk})}\n\n"
                    
            return StreamingResponse(generate(), media_type="text/event-stream")
        
        return ChatResponse(content=result, model=request.model)
    except Exception as e:
        error_detail = traceback.format_exc()
        print("=== CHAT ERROR ===")
        print(error_detail)
        print("==================")
        return JSONResponse(
            status_code=500,
            content={"error": str(e), "detail": error_detail}
        )