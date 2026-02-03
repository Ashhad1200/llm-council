import os
import asyncio
import httpx
from dotenv import load_dotenv

load_dotenv()
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"

TARGET_MODELS = [
    "openai/gpt-4o",
    "google/gemini-pro-1.5",
    "mistralai/mistral-large",
    "anthropic/claude-3.5-sonnet",
    "openai/gpt-3.5-turbo" # Baseline
]

async def test_model(model):
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:8001",
        "X-Title": "LLM Council Local",
    }
    
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": "hi"}],
    }

    print(f"Testing {model}...", end=" ", flush=True)
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(OPENROUTER_API_URL, headers=headers, json=payload)
            if resp.status_code == 200:
                print("SUCCESS")
                return True
            else:
                print(f"FAILED ({resp.status_code})")
                # print(resp.text[:200]) # debugging
                return False
    except Exception as e:
        print(f"ERROR: {e}")
        return False

async def main():
    print(f"Key: {OPENROUTER_API_KEY[:10]}...")
    results = {}
    for model in TARGET_MODELS:
        results[model] = await test_model(model)
    
    print("\nSummary:")
    for m, result in results.items():
        print(f"{m}: {'OK' if result else 'FAIL'}")

if __name__ == "__main__":
    asyncio.run(main())
