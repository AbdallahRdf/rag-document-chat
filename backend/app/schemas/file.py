import uuid
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict

class FileResponse(BaseModel):
    id: uuid.UUID
    filename: str
    file_size: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class FilesPageResponse(BaseModel):
    items: list[FileResponse]
    next_cursor: str | None = None

