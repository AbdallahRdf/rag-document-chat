import httpx
from app.core.config import settings

async def generate_answer(prompt: str, context_chunks: list[str]) -> dict[str, str]:
    formatted_context = "\n\n".join(context_chunks)
    user_content = f"Context:\n{formatted_context}\n\nQuestion: {prompt}"

    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {settings.GROQ_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": "openai/gpt-oss-20b",
                "messages": [
                    {
                        "role": "system", 
                        "content": "You are a helpful assistant. You will be provided with context and a question. Use only that context to generate a response. Do not start your answer with phrases like 'Based on this context'; answer directly."
                    },
                    {
                        "role": "user", 
                        "content": user_content
                    }
                ],
                "max_tokens": 1024
            }
        )
        response.raise_for_status()
        data = response.json()
        
    return {
        "content": data['choices'][0]['message']['content'],
        "model": data['model']
    }
