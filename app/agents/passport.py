import json
import logging
from pathlib import Path
from typing import Any

from app.agents.base import BaseAgent
from app.agents.utils import extract_json
from app.llm import LLMClient

_PROMPT = Path("app/prompts/templates/passport.txt").read_text(encoding="utf-8")


class PassportAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__("passport")
        self.llm = LLMClient()

    async def run(self, state: dict[str, Any]) -> dict[str, Any]:
        req = state["request"]
        norm = state.get("normative_context", {})
        prompt = _PROMPT.format(
            discipline_name=req.get("discipline_name", ""),
            specialization=req.get("specialization", ""),
            institute=req.get("institute", ""),
            department=req.get("department", ""),
            total_hours=req.get("total_hours", 144),
            lecture_hours=req.get("lecture_hours", 32),
            practice_hours=req.get("practice_hours", 32),
            lab_hours=req.get("lab_hours", 0),
            normative_context=json.dumps(norm, ensure_ascii=False, indent=2),
        )
        try:
            raw = await self.llm.generate(prompt)
            result = extract_json(raw)
            if result is None:
                logging.warning("PassportAgent: LLM returned non-JSON: %s", raw[:200])
                result = {"discipline_name": req.get("discipline_name", "")}
        except Exception:
            logging.exception("PassportAgent LLM error")
            result = {"discipline_name": req.get("discipline_name", "")}
        return {"passport": result}
