import requests
import json

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "phi3:latest"


def call_llm(prompt: str, max_tokens: int = 300) -> str:
    payload = {
        "model": MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0,
            "num_predict": max_tokens
        }
    }

    response = requests.post(OLLAMA_URL, json=payload)
    response.raise_for_status()

    result = response.json()
    return result["response"].strip()
