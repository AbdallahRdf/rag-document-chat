import httpx
import json
from app.core.config import settings
from app.models.message import Message


async def generate_answer(prompt: str, context_chunks: list[str], messages: list[Message]) -> dict[str, str]:
    formatted_context = "\n\n".join(context_chunks) if context_chunks else "No document context provided."
    user_content = f"Context:\n{formatted_context}\n\nQuestion: {prompt}"

    llm_messages = [
        {
            "role": "system", 
            "content": "You are a helpful AI assistant. You will be provided with optional document context, chat history, and a user question. Use the document context and history when relevant. If no document context is provided, rely on your general knowledge or the conversation history. Do not start your answer with phrases like 'Based on this context'; answer directly."
        }
    ]
    for msg in messages:
        llm_messages.append({"role": msg.role, "content": msg.content})

    llm_messages.append({"role": "user", "content": user_content})

    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {settings.GROQ_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": settings.LLM_MODEL_NAME,
                "messages": llm_messages,
                "max_tokens": 1024
            }
        )
        response.raise_for_status()
        data = response.json()
        
    return {
        "content": data['choices'][0]['message']['content'],
        "model": data['model']
    }


async def generate_streaming_answer(
    prompt: str, 
    context_chunks: list[str], 
    messages: list[Message], 
    accumulated_chunks: list[str]
):
    formatted_context = "\n\n".join(context_chunks) if context_chunks else "No document context provided."
    user_content = f"Context:\n{formatted_context}\n\nQuestion: {prompt}"

    llm_messages = [
        {
            "role": "system", 
            "content": "You are a helpful AI assistant. You will be provided with optional document context, chat history, and a user question. Use the document context and history when relevant. If no document context is provided, rely on your general knowledge or the conversation history. Do not start your answer with phrases like 'Based on this context'; answer directly."
        }
    ]

    for msg in messages:
        llm_messages.append({"role": msg.role, "content": msg.content})

    llm_messages.append({"role": "user", "content": user_content})

    async with httpx.AsyncClient() as client:
        async with client.stream(
            "POST",
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {settings.GROQ_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": settings.LLM_MODEL_NAME,
                "messages": llm_messages,
                "max_tokens": 1024,
                "stream": True
            }
        ) as response:
            response.raise_for_status()
            
            async for line in response.aiter_lines():
                if not line.strip():
                    continue

                if line.startswith("data: "):
                    data_str = line[len("data: "):].strip()

                    if data_str == "[Done]":
                        break

                    try:
                        chunk_data = json.loads(data_str)
                        delta = chunk_data["choices"][0].get("delta", {})
                        content_piece = delta.get("content")
                        
                        if content_piece:
                            accumulated_chunks.append(content_piece)
                            payload = json.dumps({"type": "content", "text": content_piece})
                            yield f"data: {payload}\n\n"
                    except json.JSONDecodeError:
                        continue

        
async def generate_chat_title(content: str) -> dict[str, str]:
    llm_messages = [
        {
            "role": "system", 
            "content": "Summarize the following user prompt into a concise, 3 to 4 word chat title. Return only the title text with no quotes, punctuation, or conversational filler."
        }
    ]

    llm_messages.append({"role": "user", "content": content})

    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {settings.GROQ_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": settings.LLM_MODEL_NAME,
                "messages": llm_messages,
                "max_tokens": 100,
                "reasoning_effort": "low"
            }
        )
        response.raise_for_status()
        data = response.json()
        print(data)
        
    return {
        "title": data['choices'][0]['message']['content'],
    }