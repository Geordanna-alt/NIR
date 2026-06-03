from app.llm.base import BaseLLMProvider
from app.llm.metrics import LLMMetrics
from app.llm.ollama import OllamaProvider
from app.llm.openai import OpenAIProvider


class LLMClient:
    _provider: BaseLLMProvider | None = None
    metrics = LLMMetrics()

    def __init__(self) -> None:
        self._provider = self._get_provider()

    @classmethod
    def _get_provider(cls) -> BaseLLMProvider:
        if cls._provider is not None:
            return cls._provider
        from app.config import settings

        match settings.llm_provider:
            case "openai":
                cls._provider = OpenAIProvider()
            case _:
                cls._provider = OllamaProvider()
        return cls._provider

    async def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> str:
        return await self._provider.generate(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=temperature,
            max_tokens=max_tokens,
            metrics=self.metrics,
        )

    async def close(self) -> None:
        await self._provider.close()

    @classmethod
    def reset_provider(cls) -> None:
        cls._provider = None


__all__ = [
    "BaseLLMProvider",
    "LLMClient",
    "LLMMetrics",
    "OllamaProvider",
    "OpenAIProvider",
]
