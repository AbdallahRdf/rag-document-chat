def chunk_text(text: str, chunk_size: int = 300, chunk_overlap: int = 50, separators: list[str] | None = None) -> list[str]:
    text = text.strip()
    if not text:
        return []
    
    if len(text) <= chunk_size:
        return [text]

    if separators is None:
        separators = ["\n\n", "\n", " ", ""]

    # Choose highest-level separator present in text
    separator = separators[-1]
    for s in separators:
        if s == "":
            separator = ""
            break
        if s in text:
            separator = s
            break

    splits = text.split(separator) if separator != "" else list(text)

    # Next separator level for recursive calls on oversized pieces
    next_separators = separators[separators.index(separator) + 1:] if separator in separators else []

    good_splits = []
    for s in splits:
        if len(s) > chunk_size and next_separators:
            good_splits.extend(chunk_text(s, chunk_size, chunk_overlap, next_separators))
        else:
            if s.strip():
                good_splits.append(s.strip())

    # Recombine splits up to chunk_size with overlap
    chunks = []
    current_chunk = []
    current_length = 0

    for piece in good_splits:
        piece_length = len(piece) + (len(separator) if separator != "" else 0)

        if current_length + piece_length > chunk_size and current_chunk:
            chunk_str = (separator if separator != "" else " ").join(current_chunk).strip()
            if chunk_str:
                chunks.append(chunk_str)

            # Retain pieces for overlap
            while current_chunk and current_length > chunk_overlap:
                removed = current_chunk.pop(0)
                current_length -= (len(removed) + (len(separator) if separator != "" else 0))

        current_chunk.append(piece)
        current_length += piece_length

    if current_chunk:
        chunk_str = (separator if separator != "" else " ").join(current_chunk).strip()
        if chunk_str:
            chunks.append(chunk_str)

    return chunks