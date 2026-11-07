import base64
import json
import uuid
from datetime import datetime

def encode_cursor(last_activity_at: datetime, chat_id: uuid.UUID) -> str:
    """Encodes the last item's timestamp and ID into a safe base64 cursor string."""
    payload = {
        "last_activity_at": last_activity_at.isoformat(),
        "id": str(chat_id)
    }
    json_data = json.dumps(payload)
    return base64.urlsafe_b64encode(json_data.encode("utf-8")).decode("utf-8")


def decode_cursor(cursor: str) -> tuple[datetime, uuid.UUID]:
    """Decodes a base64 cursor string back into a datetime and UUID."""
    try:
        decoded_bytes = base64.urlsafe_b64decode(cursor.encode("utf-8"))
        cursor_data = json.loads(decoded_bytes.decode("utf-8"))
        
        cursor_time = datetime.fromisoformat(cursor_data["last_activity_at"])
        cursor_id = uuid.UUID(cursor_data["id"])
        
        return cursor_time, cursor_id
    except Exception:
        raise ValueError("Invalid cursor format")