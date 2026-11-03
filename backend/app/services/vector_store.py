import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.chunk import Chunk
from app.models.file import File

async def save_document_chunks(
    db_session: AsyncSession, 
    file_id: uuid.UUID,
    embeddings: list[list[float]], 
    chunks: list[str]
) -> None:
    if len(chunks) != len(embeddings):
        raise ValueError("chunks and embeddings must have the same length")

    db_chunks = [
        Chunk(
            content=chunk,
            embedding=embedding,
            file_id=file_id
        )
        for chunk, embedding in zip(chunks, embeddings)
    ]
 
    db_session.add_all(db_chunks)


async def search_similar_chunks(
    db_session: AsyncSession,
    query_embedding: list[float], 
    file_ids: list[uuid.UUID],
    top_k: int = 3
) -> list[dict[str, str]]:
    if not file_ids:
        return []
    
    stmt = (
        select(Chunk.content, File.id, File.filename)
        .join(File, File.id == Chunk.file_id)
        .where(Chunk.file_id.in_(file_ids))
        .order_by(Chunk.embedding.l2_distance(query_embedding))
        .limit(top_k)
    )
    result = await db_session.execute(stmt)

    sources = []
    for row in result.all():
        sources.append({
            "content": row.content,
            "file_id": str(row.id),
            "filename": row.filename
        })

    return sources