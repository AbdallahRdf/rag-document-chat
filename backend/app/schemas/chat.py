from pydantic import BaseModel, Field

class ChatRequest(BaseModel):
    prompt: str
    top_k: int = Field(default=3, le=10, ge=1)


class ChatResponse(BaseModel):
    answer: str
    sources: list[str]
    model: str