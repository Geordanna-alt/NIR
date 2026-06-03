import json
import logging
from pathlib import Path
from typing import Any

from app.agents.base import BaseAgent
from app.agents.utils import NO_RAG_MESSAGE, extract_json
from app.llm import LLMClient
from app.rag.retrieval import retrieve_context

_PROMPT = Path("app/prompts/templates/practice.txt").read_text(encoding="utf-8")


class PracticeAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__("practice")
        self.llm = LLMClient()

    async def run(self, state: dict[str, Any]) -> dict[str, Any]:
        req = state["request"]
        rpd = state.get("rpd", {})
        discipline = req.get("discipline_name", "")

        rag_context = retrieve_context(f"Практика лабораторные {discipline}", top_k=5)

        prompt = _PROMPT.format(
            discipline=discipline,
            rpd=json.dumps(rpd, ensure_ascii=False, indent=2),
            rag_context=rag_context or NO_RAG_MESSAGE,
        )
        try:
            raw = await self.llm.generate(prompt)
            result = extract_json(raw)
            if result is None:
                logging.warning("PracticeAgent: LLM returned non-JSON: %s", raw[:200])
                result = {"labs": [], "practice_tasks": [], "grading_criteria": []}
        except Exception:
            logging.exception("PracticeAgent LLM error")
            result = {"labs": [], "practice_tasks": [], "grading_criteria": []}
        return {"practice": result}
