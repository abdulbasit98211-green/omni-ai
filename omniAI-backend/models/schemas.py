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
    temperature: Optional[float] = 0.7
    max_tokens: Optional[int] = 2000


class ChatResponse(BaseModel):
    content: str
    model: str
    tokens_used: Optional[int] = None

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

