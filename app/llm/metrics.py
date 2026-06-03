from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass
class LLMCallRecord:
    provider: str
    model: str
    prompt_tokens: int
    completion_tokens: int
    latency_ms: float
    success: bool
    temperature: float | None
    max_tokens: int | None
    error: str | None = None
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class LLMMetrics:
    def __init__(self) -> None:
        self.records: list[LLMCallRecord] = []

    def record_call(
        self,
        provider: str,
        model: str,
        prompt: str,
        response: str,
        latency_ms: float,
        success: bool,
        temperature: float | None = None,
        max_tokens: int | None = None,
        error: str | None = None,
    ) -> LLMCallRecord:
        record = LLMCallRecord(
            provider=provider,
            model=model,
            prompt_tokens=self._estimate_tokens(prompt),
            completion_tokens=self._estimate_tokens(response),
            latency_ms=latency_ms,
            success=success,
            temperature=temperature,
            max_tokens=max_tokens,
            error=error,
        )
        self.records.append(record)
        return record

    def summary(self) -> dict[str, Any]:
        if not self.records:
            return {"total_calls": 0}

        total = len(self.records)
        successes = sum(1 for r in self.records if r.success)
        latencies = [r.latency_ms for r in self.records if r.success]
        tokens_in = sum(r.prompt_tokens for r in self.records)
        tokens_out = sum(r.completion_tokens for r in self.records)
        models = list({r.model for r in self.records})

        return {
            "total_calls": total,
            "successful": successes,
            "failed": total - successes,
            "avg_latency_ms": round(sum(latencies) / len(latencies), 1) if latencies else 0,
            "total_prompt_tokens": tokens_in,
            "total_completion_tokens": tokens_out,
            "total_tokens": tokens_in + tokens_out,
            "models_used": models,
        }

    def dump_records(self) -> list[dict[str, Any]]:
        return [
            {
                "provider": r.provider,
                "model": r.model,
                "prompt_tokens": r.prompt_tokens,
                "completion_tokens": r.completion_tokens,
                "latency_ms": r.latency_ms,
                "success": r.success,
                "temperature": r.temperature,
                "max_tokens": r.max_tokens,
                "error": r.error,
                "timestamp": r.timestamp,
            }
            for r in self.records
        ]

    @staticmethod
    def _estimate_tokens(text: str) -> int:
        return len(text) // 4
