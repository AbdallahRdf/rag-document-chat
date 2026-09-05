from utils import generate_embeddings
import psycopg2
import requests
import os
from dotenv import load_dotenv

def query_embeddings(embedding):
    conn = psycopg2.connect(host="localhost", user="postgres", password="postgres", database="rag_engine_db")
    cursor = conn.cursor()

    cursor.execute("""SELECT content, embedding <-> %s as distance
        FROM documents
        ORDER BY distance
        LIMIT 3
    """, (str(embedding),))

    chunks = []
    for row in cursor:
        chunks.append(row[0])

    conn.commit()
    conn.close()

    return chunks

def ask_llm(query, chunks):
    load_dotenv()
    api_key = os.getenv("GROQ_API_KEY")

    prompt = f"Answer the question based ONLY on this context: {chunks}. Question: {query}"

    response = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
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