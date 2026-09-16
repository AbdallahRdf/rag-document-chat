from pydantic import BaseModel, Field

class IngestRequest(BaseModel):
    content: str = Field(min_length=200)
    chunk_size: int = Field(default=300, ge=200, le=1000)
    chunk_overlap: int = Field(default=50, ge=20, le=200)


class IngestResponse(BaseModel):
    status: str
    chunks_processed: int = Field(ge=1)
    message: str