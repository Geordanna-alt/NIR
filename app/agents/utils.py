import json
import re
from typing import Any

NO_RAG_MESSAGE = (
    "Контекст из документов недоступен. "
    "Используй свои профессиональные знания для генерации."
)


def extract_json(raw: str) -> dict[str, Any] | None:
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        pass
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            pass
    return None
