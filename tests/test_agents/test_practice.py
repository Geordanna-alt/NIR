from unittest.mock import AsyncMock, patch

import pytest

from app.agents.practice import PracticeAgent


@pytest.mark.asyncio
async def test_practice_agent_success(filled_state):
    agent = PracticeAgent()
    agent.llm.generate = AsyncMock(
        return_value=(
            '{"labs": [{"title": "Лаб 1", "objective": "Цель", "tasks": ["Задача 1"], '
            '"equipment": ["ПО"], "duration_minutes": 180}], '
            '"practice_tasks": ["Задание 1"], '
            '"grading_criteria": [{"competency": "ОПК-1", "form": "лаба", '
            '"criteria": ["К1"], "max_score": 100}]}'
        )
    )
    with patch("app.agents.practice.retrieve_context", return_value=""):
        result = await agent.run(filled_state)

    assert result["practice"]["labs"][0]["title"] == "Лаб 1"
    assert len(result["practice"]["grading_criteria"]) == 1


@pytest.mark.asyncio
async def test_practice_agent_llm_error(filled_state):
    agent = PracticeAgent()
    agent.llm.generate = AsyncMock(side_effect=Exception("LLM down"))
    with patch("app.agents.practice.retrieve_context", return_value=""):
        result = await agent.run(filled_state)

    assert result["practice"]["labs"] == []
