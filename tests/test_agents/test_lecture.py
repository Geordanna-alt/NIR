from unittest.mock import AsyncMock, patch

import pytest

from app.agents.lecture import LectureAgent


@pytest.mark.asyncio
async def test_lecture_agent_success(filled_state):
    agent = LectureAgent()
    agent.llm.generate = AsyncMock(
        return_value=(
            '{"topics": [{"title": "Лекция 1", "duration_minutes": 90, '
            '"key_points": ["Точка 1"], "content_summary": "Кратко"}]}'
        )
    )
    with patch("app.agents.lecture.retrieve_context", return_value=""):
        result = await agent.run(filled_state)

    assert result["lecture"]["topics"][0]["title"] == "Лекция 1"


@pytest.mark.asyncio
async def test_lecture_agent_llm_error(filled_state):
    agent = LectureAgent()
    agent.llm.generate = AsyncMock(side_effect=Exception("LLM down"))
    with patch("app.agents.lecture.retrieve_context", return_value=""):
        result = await agent.run(filled_state)

    assert result["lecture"]["topics"] == []
