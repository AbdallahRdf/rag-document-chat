from utils import generate_embeddings
import psycopg2

def chunk_by_char(data: str, size: int = 300, overlap: int = 50):
    chunks = []
    i = 0
    while i < len(data):
        chunks.append(data[i:i+size])
        i = min(len(data), i + size - overlap)

    return chunks

def store_embeddings(embeddings, chunks):
    conn = psycopg2.connect(host="localhost", user="postgres", password="postgres", database="rag_engine_db")
    cursor = conn.cursor()
    cursor.execute("CREATE EXTENSION IF NOT EXISTS vector")
    cursor.execute("""CREATE TABLE IF NOT EXISTS documents (
        id SERIAL PRIMARY KEY,
        content TEXT NOT NULL,
        embedding VECTOR(384),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )""")

    for chunk, embedding in zip(chunks, embeddings):
        cursor.execute("INSERT INTO documents (content, embedding) VALUES (%s, %s)", (chunk, str(embedding)))
    
    conn.commit()
    conn.close()


if __name__ == "__main__":
    with open('sample.txt', 'r') as f:
        data=f.read()

    chunks = chunk_by_char(data)
    embeddings = generate_embeddings(chunks)

    store_embeddings(embeddings, chunks)