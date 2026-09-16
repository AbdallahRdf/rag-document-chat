def chunk_text(text: str, chunk_size: int = 300, chunk_overlap: int = 50) -> list[str]:
    chunks = []
    if len(text) <= chunk_size:
        chunks.append(text)
        return chunks
    
    i = 0
    while i < len(text):
        chunks.append(text[i:i+chunk_size])
        i = min(len(text), i + chunk_size - chunk_overlap)

    return chunks