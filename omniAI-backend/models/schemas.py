from pydantic import BaseModel
from typing import Literal, List, Optional, Any, Union

class ChatMessage(BaseModel):
    role: Literal["user", "assistant", "system"]
    content: Union[str, List[Any]]


class ChatRequest(BaseModel):
    model: str
    messages: List[ChatMessage]
    stream: bool = False
    use_search: bool = False
    auto_routing: bool = False
    compare_model: Optional[str] = None  # Phase 2
    session_id: Optional[str] = None    # Phase 3
    temperature: Optional[float] = 0.7
    max_tokens: Optional[int] = 2000


class ChatResponse(BaseModel):
    content: str
    model: str
    tokens_used: Optional[int] = None
    routed_model: Optional[str] = None
    route_reason: Optional[str] = None

class HistoryItem(BaseModel):
    id: str
    title: str
    model: str
    updated_at: str
    preview: Optional[str] = None

class SessionDetail(BaseModel):
    id: str
    title: str
    model: str
    messages: List[ChatMessage]

