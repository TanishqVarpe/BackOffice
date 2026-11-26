"""Small OpenRouter chat completion helper."""

import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")


def generate(prompt: str, model: str | None = None, *, system: str | None = None) -> str:
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError("OPENROUTER_API_KEY is missing. Add it to the project .env file.")
    client = OpenAI(api_key=api_key, base_url="https://openrouter.ai/api/v1")
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    result = client.chat.completions.create(
        model=model or os.getenv("OPENROUTER_MODEL", "openrouter/free"),
        messages=messages,
    )
    return result.choices[0].message.content or ""
