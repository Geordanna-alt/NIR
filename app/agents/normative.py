import json
import logging
from pathlib import Path
from typing import Any

from app.agents.base import BaseAgent
from app.llm import LLMClient
from app.rag.retrieval import retrieve_context

_PROMPT = Path("app/prompts/templates/normative.txt").read_text(encoding="utf-8")


class NormativeAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__("normative")
        self.llm = LLMClient()

    async def run(self, state: dict[str, Any]) -> dict[str, Any]:
        req = state["request"]
        discipline = req.get("discipline_name", "")
        specialization = req.get("specialization", "")

        rag_context = retrieve_context(f"ФГОС {specialization} {discipline}", top_k=3)

        prompt = _PROMPT.format(
            discipline_name=discipline,
            specialization=specialization,
            rag_context=rag_context or "Нет данных",
        )

        try:
            raw = await self.llm.generate(prompt)
            result = json.loads(raw)
        except Exception:
            logging.exception("NormativeAgent LLM error")
            result = {"constraints": [], "competency_rules": [], "requirements": []}

        return {"normative_context": result}
