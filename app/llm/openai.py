import logging
import time

from openai import AsyncOpenAI

from app.config import settings
from app.llm.base import BaseLLMProvider
from app.llm.metrics import LLMMetrics


class OpenAIProvider(BaseLLMProvider):
    def __init__(self) -> None:
        self.model = settings.llm_model
        self._client: AsyncOpenAI | None = None

    @property
    def client(self) -> AsyncOpenAI:
        if self._client is None:
            kwargs: dict = {
                "api_key": settings.openai_api_key or None,
                "base_url": settings.openai_base_url or None,
            }
            if settings.yandex_folder_id:
                kwargs["project"] = settings.yandex_folder_id
                kwargs["default_headers"] = {"x-folder-id": settings.yandex_folder_id}
            self._client = AsyncOpenAI(**kwargs)
        return self._client

    async def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
        metrics: LLMMetrics | None = None,
    ) -> str:
        messages: list[dict[str, str]] = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        start = time.monotonic()
        try:
            resp = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature or settings.llm_temperature,
                max_tokens=max_tokens or settings.llm_max_tokens,
                response_format={"type": "json_object"},
            )
            text = resp.choices[0].message.content or ""
            latency = (time.monotonic() - start) * 1000
            if metrics:
                metrics.record_call(
                    provider="openai",
                    model=self.model,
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
            logging.exception("OpenAI generation failed")
            if metrics:
                metrics.record_call(
                    provider="openai",
                    model=self.model,
                    prompt=prompt,
                    response="",
                    latency_ms=latency,
                    success=False,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    error=str(e),
                )
            raise

    async def close(self) -> None:
        if self._client:
            await self._client.aclose()
            self._client = None
