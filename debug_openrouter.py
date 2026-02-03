
import os
import asyncio
import httpx
from dotenv import load_dotenv

load_dotenv()
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"

async def test():
    print(f"Testing Key: {OPENROUTER_API_KEY[:10]}...")
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        # OpenRouter often requests these
        "HTTP-Referer": "http://localhost:8001",
        "X-Title": "LLM Council Local",
    }
    
    # Try a very standard model
    model = "openai/gpt-3.5-turbo"
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": "hi"}],
    }

    print(f"Requesting {model}...")
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.post(OPENROUTER_API_URL, headers=headers, json=payload)
            print(f"Status: {resp.status_code}")
            print(f"Response: {resp.text}")
    except Exception as e:
        print(f"Exception: {e}")

if __name__ == "__main__":
    asyncio.run(test())
