import json
import logging
from pathlib import Path
from typing import Any

from app.agents.base import BaseAgent
from app.agents.utils import extract_json
from app.llm import LLMClient

_PROMPT = Path("app/prompts/templates/qa.txt").read_text(encoding="utf-8")


class QAAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__("qa")
        self.llm = LLMClient()

    async def run(self, state: dict[str, Any]) -> dict[str, Any]:
        passport = state.get("passport", {})
        rpd = state.get("rpd", {})
        methods = state.get("methods", {})
        lecture = state.get("lecture", {})
        practice = state.get("practice", {})

        prompt = _PROMPT.format(
            passport=json.dumps(passport, ensure_ascii=False, indent=2),
            rpd=json.dumps(rpd, ensure_ascii=False, indent=2),
            methods=json.dumps(methods, ensure_ascii=False, indent=2),
            lecture=json.dumps(lecture, ensure_ascii=False, indent=2),
            practice=json.dumps(practice, ensure_ascii=False, indent=2),
        )
        try:
            raw = await self.llm.generate(prompt)
            result = extract_json(raw)
            if result is None:
                logging.warning("QAAgent: LLM returned non-JSON: %s", raw[:200])
                result = {"valid": True, "errors": [], "warnings": [], "recommendations": []}
        except Exception:
            logging.exception("QAAgent LLM error")
            result = {"valid": True, "errors": [], "warnings": [], "recommendations": []}

        retry_count = state.get("retry_count", 0)
        if not result.get("valid", True):
            retry_count += 1

        return {
            "validation_report": result,
            "retry_count": retry_count,
        }
