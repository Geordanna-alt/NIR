import json
import logging
from pathlib import Path
from typing import Any

from app.agents.base import BaseAgent
from app.llm import LLMClient
from app.rag.retrieval import retrieve_context

_PROMPT = Path("app/prompts/templates/rpd.txt").read_text(encoding="utf-8")


class RPDAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__("rpd")
        self.llm = LLMClient()

    async def run(self, state: dict[str, Any]) -> dict[str, Any]:
        req = state["request"]
        passport = state.get("passport", {})
        norm = state.get("normative_context", {})
        discipline = req.get("discipline_name", "")

        rag_context = retrieve_context(
            f"Лекции {discipline} рабочая программа", top_k=3
        )

        prompt = _PROMPT.format(
            passport=json.dumps(passport, ensure_ascii=False, indent=2),
            normative_context=json.dumps(norm, ensure_ascii=False, indent=2),
            rag_context=rag_context or "Нет данных",
        )
        try:
            raw = await self.llm.generate(prompt)
            result = json.loads(raw)
        except Exception:
            logging.exception("RPDAgent LLM error")
            result = {"sections": [], "literature": {"main": [], "additional": []}}
        return {"rpd": result}
