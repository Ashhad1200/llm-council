"""Configuration for the LLM Council."""

import os
from dotenv import load_dotenv

load_dotenv()

# OpenRouter API key
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

# Council members - list of model identifiers (prefix with ollama/ for local)
COUNCIL_MODELS = [
    "ollama/llama3:latest",
    "ollama/mistral:latest",
    "ollama/phi3:latest",
    # "ollama/gemma:latest", # Commented out for speed
]

# Chairman model - synthesizes final response
CHAIRMAN_MODEL = "ollama/llama3:latest"

# OpenRouter API endpoint
OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"

# Data directory for conversation storage
DATA_DIR = "data/conversations"
