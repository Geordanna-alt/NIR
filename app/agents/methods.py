import json
import logging
from pathlib import Path
from typing import Any

from app.agents.base import BaseAgent
from app.agents.utils import extract_json
from app.llm import LLMClient

_PROMPT = Path("app/prompts/templates/methods.txt").read_text(encoding="utf-8")


class MethodsAgent(BaseAgent):
    def __init__(self) -> None:
        super().__init__("methods")
        self.llm = LLMClient()

    async def run(self, state: dict[str, Any]) -> dict[str, Any]:
        rpd = state.get("rpd", {})
        prompt = _PROMPT.format(
            rpd=json.dumps(rpd, ensure_ascii=False, indent=2),
        )
        try:
            raw = await self.llm.generate(prompt)
            result = extract_json(raw)
            if result is None:
                logging.warning("MethodsAgent: LLM returned non-JSON: %s", raw[:200])
                result = {"guidelines": [], "self_study_materials": [], "recommendations": []}
        except Exception:
            logging.exception("MethodsAgent LLM error")
            result = {"guidelines": [], "self_study_materials": [], "recommendations": []}
        return {"methods": result}
