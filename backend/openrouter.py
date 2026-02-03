"""OpenRouter API client for making LLM requests."""

import httpx
from typing import List, Dict, Any, Optional
from .config import OPENROUTER_API_KEY, OPENROUTER_API_URL


async def query_model(
    model: str,
    messages: List[Dict[str, str]],
    timeout: float = 120.0
) -> Optional[Dict[str, Any]]:
    """
    Query a single model via OpenRouter API.

    Args:
        model: OpenRouter model identifier (e.g., "openai/gpt-4o")
        messages: List of message dicts with 'role' and 'content'
        timeout: Request timeout in seconds

    Returns:
        Response dict with 'content' and optional 'reasoning_details', or None if failed
    """
"""OpenRouter and Ollama API client for making LLM requests."""

import httpx
from typing import List, Dict, Any, Optional
from .config import OPENROUTER_API_KEY, OPENROUTER_API_URL

OLLAMA_API_URL = "http://127.0.0.1:11434/api/chat"

async def query_model(
    model: str,
    messages: List[Dict[str, str]],
    timeout: float = 120.0
) -> Optional[Dict[str, Any]]:
    """
    Query a single model via OpenRouter or Ollama.
    
    If model starts with "ollama/", it routes to local Ollama instance.
    Otherwise, it routes to OpenRouter.
    """
    
    # --- OLLAMA LOCAL ROUTE ---
    if model.startswith("ollama/"):
        real_model_name = model.replace("ollama/", "")
        
        payload = {
            "model": real_model_name,
            "messages": messages,
            "stream": False
        }
        
        try:
            async with httpx.AsyncClient(timeout=timeout) as client:
                response = await client.post(OLLAMA_API_URL, json=payload)
                
                if response.status_code != 200:
                    print(f"Error querying Ollama {real_model_name}: {response.status_code} - {response.text}")
                    return None
                    
                data = response.json()
                return {
                    'content': data['message']['content'],
                    'reasoning_details': None # Ollama doesn't standardize this yet
                }
        except Exception as e:
            print(f"Exception querying Ollama {real_model_name}: {e}")
            return None


    # --- OPENROUTER ROUTE ---
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:8001",
        "X-Title": "LLM Council Local",
    }

    # Model Masquerade: Map future/parody names to the ONLY working model (gpt-3.5-turbo)
    MODEL_ALIASES = {
        "openai/gpt-5.1": "openai/gpt-3.5-turbo",
        "google/gemini-3-pro-preview": "openai/gpt-3.5-turbo",
        "anthropic/claude-sonnet-4.5": "openai/gpt-3.5-turbo",
        "x-ai/grok-4": "openai/gpt-3.5-turbo",
        "google/gemini-2.5-flash": "openai/gpt-3.5-turbo"
    }
    
    # Use alias if available, otherwise use original
    api_model = MODEL_ALIASES.get(model, model)

    payload = {
        "model": api_model,
        "messages": messages,
    }

    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.post(
                OPENROUTER_API_URL,
                headers=headers,
                json=payload
            )
            
            if response.status_code != 200:
                print(f"Error querying model {model} (mapped to {api_model}): Status {response.status_code}, Response: {response.text}")
                return None
                
            response.raise_for_status()

            data = response.json()
            message = data['choices'][0]['message']

            return {
                'content': message.get('content'),
                'reasoning_details': message.get('reasoning_details')
            }

    except Exception as e:
        print(f"Error querying model {model}: {e}")
        return None



async def query_models_parallel(
    models: List[str],
    messages: List[Dict[str, str]]
) -> Dict[str, Optional[Dict[str, Any]]]:
    """
    Query multiple models in parallel.

    Args:
        models: List of OpenRouter model identifiers
        messages: List of message dicts to send to each model

    Returns:
        Dict mapping model identifier to response dict (or None if failed)
    """
    import asyncio

    # Create tasks for all models
    tasks = [query_model(model, messages) for model in models]

    # Wait for all to complete
    responses = await asyncio.gather(*tasks)

    # Map models to their responses
    return {model: response for model, response in zip(models, responses)}
