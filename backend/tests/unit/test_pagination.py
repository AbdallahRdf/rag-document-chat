import pytest
import uuid
from datetime import datetime, timezone
from app.utils.pagination import encode_cursor, decode_cursor

def test_cursor_roundtrip():
    """Ensure encoding and then decoding preserves the original data accurately."""
    original_time = datetime(2026, 11, 6, 10, 30, 0, tzinfo=timezone.utc)
    original_id = uuid.uuid4()

    encoded = encode_cursor(original_time, original_id)
    decoded_time, decoded_id = decode_cursor(encoded)

    assert decoded_time == original_time
    assert decoded_id == original_id


def test_decode_invalid_base64():
    """Ensure passing garbage strings raises ValueError instead of crashing."""
    with pytest.raises(ValueError, match="Invalid cursor format"):
        decode_cursor("not-a-valid-base64-string!@#$")


def test_decode_corrupted_json():
    """Ensure valid base64 that doesn't contain valid cursor JSON raises ValueError."""
    # Base64 for "hello world" (which lacks 'timestamp' and 'id' keys)
    bad_payload = "aGVsbG8gd29ybGQ=" 
    
    with pytest.raises(ValueError, match="Invalid cursor format"):
        decode_cursor(bad_payload)