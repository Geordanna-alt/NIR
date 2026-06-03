from abc import ABC, abstractmethod

from app.llm.metrics import LLMMetrics


class BaseLLMProvider(ABC):
    @abstractmethod
    async def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
        metrics: LLMMetrics | None = None,
    ) -> str: ...

    @abstractmethod
    async def close(self) -> None: ...
