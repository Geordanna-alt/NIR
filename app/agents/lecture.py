import json
import logging
from pathlib import Path
from typing import Any

from app.agents.base import BaseAgent
from app.agents.utils import NO_RAG_MESSAGE, extract_json
from app.llm import LLMClient
from app.rag.retrieval import retrieve_context

_PROMPT = Path("app/prompts/templates/lecture.txt").read_text(encoding="utf-8")


class LectureAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__("lecture")
        self.llm = LLMClient()

    async def run(self, state: dict[str, Any]) -> dict[str, Any]:
        req = state["request"]
        rpd = state.get("rpd", {})
        discipline = req.get("discipline_name", "")

        rag_context = retrieve_context(f"Лекции {discipline}", top_k=5)

        prompt = _PROMPT.format(
            discipline=discipline,
            rpd=json.dumps(rpd, ensure_ascii=False, indent=2),
            rag_context=rag_context or NO_RAG_MESSAGE,
        )
        try:
            raw = await self.llm.generate(prompt)
            result = extract_json(raw)
            if result is None:
                logging.warning("LectureAgent: LLM returned non-JSON: %s", raw[:200])
                result = {"topics": []}
        except Exception:
            logging.exception("LectureAgent LLM error")
            result = {"topics": []}
        return {"lecture": result}
