from pydantic import BaseModel, Field

class IngestResponse(BaseModel):
    status: str
    chunks_processed: int = Field(ge=1)
    message: str