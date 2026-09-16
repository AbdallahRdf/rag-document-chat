import httpx
from app.core.config import settings

async def generate_answer(prompt: str, context_chunks: list[str]) -> dict[str, str]:
    prompt = f"Answer the question based ONLY on this context: {context_chunks}. Question: {prompt}. Don't start your answer with 'Based on this context', answer directly"

    async with httpx.AsyncClient() as client:
        response = await client.post(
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
        response.raise_for_status()
        data = response.json()
        
    return {
        "content": data['choices'][0]['message']['content'],
        "model": data['model']
    }
