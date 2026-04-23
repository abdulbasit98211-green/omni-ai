from fastapi import APIRouter

router = APIRouter()

MODELS = [
    {"id": "chatgpt", "name": "ChatGPT", "color": "#10a37f", "description": "General tasks"},
    {"id": "claude",  "name": "Claude",  "color": "#7F77DD", "description": "Reasoning"},
    {"id": "gemini",  "name": "Gemini",  "color": "#1D9E75", "description": "Research"},
    {"id": "grok",    "name": "Grok",    "color": "#BA7517", "description": "Real-time info"},
    {"id": "monica",  "name": "Monica",  "color": "#D4537E", "description": "Conversation"},
]

@router.get("/models")
async def get_models():
    return {"models": MODELS}
