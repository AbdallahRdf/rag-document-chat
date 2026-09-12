import psycopg
import requests
from app.core.config import settings
from app.services.utils import generate_embeddings

def query_embeddings(embedding):
    with psycopg.connect(settings.DATABASE_URL) as con:
        with con.cursor() as cursor:
            cursor.execute("""
                SELECT content, embedding <-> %s::vector as distance
                FROM documents
                ORDER BY distance
                LIMIT 3
            """, (str(embedding),))

            chunks = []
            for row in cursor:
                chunks.append(row[0])

        con.commit()

    return chunks

def ask_llm(query, chunks):
    prompt = f"Answer the question based ONLY on this context: {chunks}. Question: {query}"

    response = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {settings.GROQ_API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": "qwen/qwen3.8-27b",
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 1024
        }
    )
    
    data = response.json()
    print(f"ASSISTANT: {data['choices'][0]['message']['content']}")

if __name__ == "__main__":
    while True:
        query=input("YOU: ")
        
        if str.lower(query) in ["q", "quit", "exit"]:
            break
        
        embedding = generate_embeddings(query)
        chunks = query_embeddings(embedding)
        ask_llm(query, chunks)