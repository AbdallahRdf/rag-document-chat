import psycopg

async def save_document_chunks(db: psycopg.AsyncConnection, embeddings: list[list[float]], chunks: list[str]) -> None:
    if len(chunks) != len(embeddings):
        raise ValueError("chunks and embeddings must have the same length")

    records: list[tuple[str]]  = [
        (chunk, str(embedding))
        for chunk, embedding in zip(chunks, embeddings)
    ]

    async with db.cursor() as cursor:
        await cursor.executemany(
            "INSERT INTO documents (content, embedding) VALUES (%s, %s::vector)",
            records
        )
                
    await db.commit()


async def search_similar_chunks(db: psycopg.AsyncConnection, query_embedding: list[float], top_k: int = 3) -> list[str]:
    async with db.cursor() as cursor:
        await cursor.execute("""
            SELECT content, embedding <-> %s::vector AS distance
            FROM documents
            ORDER BY distance
            LIMIT %s
        """, (str(query_embedding), top_k))

        chunks = []
        async for row in cursor:
            chunks.append(row[0])

    return chunks