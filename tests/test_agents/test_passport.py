from unittest.mock import AsyncMock

import pytest

from app.agents.passport import PassportAgent
from app.agents.utils import extract_json


@pytest.mark.asyncio
async def test_passport_agent_success(base_state):
    agent = PassportAgent()
    agent.llm.generate = AsyncMock(
        return_value=(
            '{"discipline_name": "Машинное обучение", "semester": 5, "total_hours": 144, '
            '"lecture_hours": 32, "practice_hours": 32, "lab_hours": 0, "self_study_hours": 80, '
            '"control_form": "экзамен", "competencies": ["ОПК-1"], "prerequisites": []}'
        )
    )
    result = await agent.run({**base_state, "normative_context": {"constraints": ["ОПК-1"]}})

    assert result["passport"]["discipline_name"] == "Машинное обучение"
    assert result["passport"]["semester"] == 5
    assert "ОПК-1" in result["passport"]["competencies"]


@pytest.mark.asyncio
async def test_passport_agent_llm_error(base_state):
    agent = PassportAgent()
    agent.llm.generate = AsyncMock(side_effect=Exception("LLM down"))
    result = await agent.run(base_state)

    assert result["passport"]["discipline_name"] == "Машинное обучение"


@pytest.mark.asyncio
async def test_passport_agent_markdown_json(base_state):
    agent = PassportAgent()
    agent.llm.generate = AsyncMock(
        return_value=(
            '```json\n{"discipline_name": "Машинное обучение", "semester": 5, "total_hours": 144}\n```'
        )
    )
    result = await agent.run({**base_state, "normative_context": {}})

    assert result["passport"]["discipline_name"] == "Машинное обучение"
    assert result["passport"]["semester"] == 5


@pytest.mark.asyncio
async def test_passport_agent_empty_response(base_state):
    agent = PassportAgent()
    agent.llm.generate = AsyncMock(return_value="")
    result = await agent.run(base_state)

    assert result["passport"]["discipline_name"] == "Машинное обучение"


def test_extract_json_plain():
    assert extract_json('{"a": 1}') == {"a": 1}


def test_extract_json_markdown():
    assert extract_json('```json\n{"a": 1}\n```') == {"a": 1}


def test_extract_json_markdown_no_lang():
    assert extract_json('```\n{"a": 1}\n```') == {"a": 1}


def test_extract_json_empty():
    assert extract_json("") is None


def test_extract_junk():
    assert extract_json("not json at all") is None
