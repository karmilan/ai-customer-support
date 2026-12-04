import json
import re
from typing import TypeVar

import httpx
from pydantic import BaseModel

from app.core.config import settings


T = TypeVar("T", bound=BaseModel)


class LLMError(RuntimeError):
    pass


class GroqClient:
    async def generate_json(self, prompt: str, output_model: type[T]) -> tuple[T, str]:
        if not settings.groq_api_key:
            raise LLMError("GROQ_API_KEY is not configured")

        url = "https://api.groq.com/openai/v1/chat/completions"
        payload = {
            "model": settings.groq_model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.2,
            "response_format": {"type": "json_object"},
        }
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                url,
                headers={
                    "Authorization": f"Bearer {settings.groq_api_key}",
                    "Content-Type": "application/json",
                },
                json=payload,
            )
        if response.is_error:
            raise LLMError(f"Groq API returned HTTP {response.status_code}")

        try:
            data = response.json()
            text = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError, json.JSONDecodeError) as exc:
            raise LLMError("Groq returned an invalid response") from exc

        text = text.strip()
        fenced = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", text, re.DOTALL)
        if fenced:
            text = fenced.group(1)
        try:
            parsed = json.loads(text)
            return output_model.model_validate(parsed), settings.groq_model
        except (json.JSONDecodeError, ValueError) as exc:
            raise LLMError("Groq returned invalid structured JSON") from exc
