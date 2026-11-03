import os
import uuid
from pathlib import Path

UPLOAD_DIR = Path("./storage/uploads")

def save_file_to_disk(file_bytes: bytes, original_filename: str) -> tuple[str, int]:
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    file_extension = Path(original_filename).suffix
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = UPLOAD_DIR / unique_filename

    with open(file_path, "wb") as f:
        f.write(file_bytes)

    return str(file_path), len(file_bytes)