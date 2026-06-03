import logging
import time
from typing import Any

import httpx

from app.config import settings
from app.llm.base import BaseLLMProvider
from app.llm.metrics import LLMMetrics


class OllamaProvider(BaseLLMProvider):
    def __init__(self) -> None:
        self.base_url = settings.ollama_base_url.rstrip("/")
        self.model = settings.llm_model
        self.fallback_model = settings.llm_fallback_model
        self._client: httpx.AsyncClient | None = None

    @property
    def client(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(timeout=600.0)
        return self._client

    async def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
        metrics: LLMMetrics | None = None,
    ) -> str:
        payload: dict[str, Any] = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "keep_alive": "5m",
            "options": {
                "temperature": temperature or settings.llm_temperature,
                "top_p": settings.llm_top_p,
                "num_predict": max_tokens or settings.llm_max_tokens,
                "num_ctx": settings.llm_context_window,
            },
        }
        if system_prompt:
            payload["system"] = system_prompt

        models_to_try = [self.model]
        if self.fallback_model:
            models_to_try.append(self.fallback_model)

        for attempt, model in enumerate(models_to_try):
            payload["model"] = model
            start = time.monotonic()
            try:
                resp = await self.client.post(f"{self.base_url}/api/generate", json=payload)
                resp.raise_for_status()
                data = resp.json()
                text = data.get("response", "")
                latency = (time.monotonic() - start) * 1000
                if metrics:
                    metrics.record_call(
                        provider="ollama",
                        model=model,
                        prompt=prompt,
                        response=text,
                        latency_ms=latency,
                        success=True,
                        temperature=temperature,
                        max_tokens=max_tokens,
                    )
                return text
            except Exception as e:
                latency = (time.monotonic() - start) * 1000
                logging.warning("Ollama attempt %d failed (%s): %s", attempt + 1, model, e)
                if metrics:
                    metrics.record_call(
                        provider="ollama",
                        model=model,
                        prompt=prompt,
                        response="",
                        latency_ms=latency,
                        success=False,
                        temperature=temperature,
                        max_tokens=max_tokens,
                        error=str(e),
                    )
                if attempt == 1:
                    raise
        return ""

    async def close(self) -> None:
        if self._client:
            await self._client.aclose()
            self._client = None
