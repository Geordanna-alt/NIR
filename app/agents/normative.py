import logging
from pathlib import Path
from typing import Any

from app.agents.base import BaseAgent
from app.agents.utils import NO_RAG_MESSAGE, extract_json
from app.llm import LLMClient
from app.rag.retrieval import retrieve_context

_PROMPT = Path("app/prompts/templates/normative.txt").read_text(encoding="utf-8")

_DEFAULT = {"constraints": [], "competency_rules": [], "requirements": []}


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
            rag_context=rag_context or NO_RAG_MESSAGE,
        )

        try:
            raw = await self.llm.generate(prompt)
            result = extract_json(raw)
            if result is None:
                logging.warning("NormativeAgent: LLM returned non-JSON: %s", raw[:200])
                result = dict(_DEFAULT)
        except Exception:
            logging.exception("NormativeAgent LLM error")
            result = dict(_DEFAULT)

        return {"normative_context": result}
