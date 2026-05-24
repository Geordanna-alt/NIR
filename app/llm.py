import logging
from typing import Any

import httpx

from app.config import settings


class LLMClient:
    def __init__(self) -> None:
        self.base_url = settings.ollama_base_url.rstrip("/")
        self.model = settings.llm_model
        self.fallback_model = settings.llm_fallback_model
        self.client = httpx.AsyncClient(timeout=120.0)

    async def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> str:
        payload: dict[str, Any] = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature or settings.llm_temperature,
                "top_p": settings.llm_top_p,
                "num_predict": max_tokens or settings.llm_max_tokens,
            },
        }
        if system_prompt:
            payload["system"] = system_prompt

        for attempt, model in enumerate([self.model, self.fallback_model]):
            payload["model"] = model
            try:
                resp = await self.client.post(
                    f"{self.base_url}/api/generate",
                    json=payload,
                )
                resp.raise_for_status()
                data = resp.json()
                return data.get("response", "")
            except Exception as e:
                logging.warning("LLM attempt %d failed (%s): %s", attempt + 1, model, e)
                if attempt == 1:
                    raise

        return ""

    async def close(self) -> None:
        await self.client.aclose()
