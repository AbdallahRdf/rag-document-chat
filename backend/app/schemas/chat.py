import uuid
from pydantic import BaseModel, Field

class ChatRequest(BaseModel):
    prompt: str = Field(..., min_length=1)
    chat_id: uuid.UUID | None = None
    search_all_files: bool = False
    top_k: int = Field(default=3, le=10, ge=1)


class ChatResponse(BaseModel):
    chat_id: str
    answer: str
    model: str
    sources: list[dict[str, str]]


class ChatTitleResponse(BaseModel):
    title: str