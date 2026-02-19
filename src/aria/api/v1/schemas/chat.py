from typing import List, Optional

from pydantic import BaseModel


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatCompletionRequest(BaseModel):
    model: Optional[str] = "default-model"
    messages: List[ChatMessage]
    stream: bool = False
    session_id: Optional[str] = None  # Server-side thread tracking
