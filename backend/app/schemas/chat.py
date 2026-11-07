import uuid
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict

class ChatExecutionRequest(BaseModel):
    prompt: str = Field(..., min_length=1)
    chat_id: uuid.UUID | None = None
    search_all_files: bool = False
    top_k: int = Field(default=3, le=10, ge=1)


class ChatExecutionResponse(BaseModel):
    chat_id: str
    answer: str
    model: str
    sources: list[dict[str, str]]


class ChatTitleRequest(BaseModel):
    title: str = Field(..., min_length=1)


class ChatTitleResponse(BaseModel):
    title: str


class ChatResponse(BaseModel):
    id: uuid.UUID
    title: str
    created_at: datetime
    last_activity_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ChatsPageResponse(BaseModel):
    items: list[ChatResponse]
    next_cursor: str | None = None


class ChatMessagesResponse(BaseModel):
    id: uuid.UUID
    content: str
    role: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ChatMessagesPageResponse(BaseModel):
    items: list[ChatMessagesResponse]
    next_cursor: str | None = None
