# RAG Document Chat

A full-stack Retrieval-Augmented Generation (RAG) chat application for querying documents (`PDF`, `MD`, `TXT`), built with a FastAPI and PostgreSQL (`pgvector`) backend and a Next.js frontend. Supports user authentication, persistent conversation threads, document ingestion/chunking, vector similarity search, and streamed responses via the Groq API.

> **Status:** Backend API and core RAG pipeline in place; Next.js frontend is currently under development.

## Tech Stack
- **Backend & API:** Python, FastAPI
- **Frontend (In Progress):** Next.js
- **Database & Vector Search:** PostgreSQL, `pgvector`
- **Embeddings & LLM:** `all-MiniLM-L6-v2`, Groq API (`gpt-oss-20b`)

## Core Features
- **Document Chat over Files:** Upload and process `PDF`, `MD`, and `TXT` files into chunks and embeddings for grounded answers.
- **Authentication & Sessions:** User registration/login and protected conversation threads.
- **Vector Retrieval & Streaming:** Semantic similarity lookup with `pgvector` and streamed responses from the Groq API using conversation context.

## Local Setup (Without Docker)

### 1. Prerequisites
* Python 3.10+
* PostgreSQL 15+ installed and running locally
* `pgvector` extension installed for your PostgreSQL version
* A Groq API key

### 2. Database Setup
1. Connect to PostgreSQL and create the database:
```sql
   CREATE DATABASE rag_db;
```

2. Connect to `rag_db` and enable `pgvector`:
```sql
\c rag_db
CREATE EXTENSION IF NOT EXISTS vector;
```



### 3. Application Setup

1. Clone the repository and create a virtual environment:
```bash
git clone https://github.com/AbdallahRdf/rag-document-chat.git
cd rag-document-chat/backend
python -m venv venv
source venv/bin/activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt

```


3. Configure environment variables:
```bash
cp .env.example .env

```


Fill in your local `DATABASE_URL`, `JWT_SECRET`, and `GROQ_API_KEY`.
4. Run migrations (if using Alembic) and start the server:
```bash
# alembic upgrade head
uvicorn app.main:app --reload
```


5. Open interactive API docs at `http://127.0.0.1:8000/docs`.