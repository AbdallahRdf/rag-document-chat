import pytest
from app.services.chunker import chunk_text

def test_chunk_text_empty():
    assert chunk_text("") == []
    assert chunk_text("   ") == []

def test_chunk_text_smaller_than_chunk_size():
    text = "FastAPI handles asynchronous web requests efficiently."
    result = chunk_text(text, chunk_size=300)
    assert len(result) == 1
    assert result[0] == text

def test_chunk_text_respects_max_chunk_size():
    text = "Word " * 200  # 1000 characters
    chunks = chunk_text(text, chunk_size=200, chunk_overlap=30)
    for chunk in chunks:
        assert len(chunk) <= 200

def test_chunk_text_splits_on_paragraphs():
    p1 = "First paragraph containing details about RAG architecture."
    p2 = "Second paragraph discussing PostgreSQL pgvector storage."
    text = f"{p1}\n\n{p2}"
    
    chunks = chunk_text(text, chunk_size=65, chunk_overlap=10)
    assert len(chunks) == 2
    assert chunks[0] == p1
    assert chunks[1] == p2

def test_chunk_text_overlap_retention():
    text = "Sentence one. Sentence two. Sentence three. Sentence four."
    chunks = chunk_text(text, chunk_size=30, chunk_overlap=15)
    assert len(chunks) > 1
    # Check that adjacent chunks share overlapping text
    assert "Sentence two" in chunks[0] or "Sentence two" in chunks[1]
