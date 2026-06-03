from unittest.mock import AsyncMock, patch

import pytest

from app.agents.rpd import RPDAgent


@pytest.mark.asyncio
async def test_rpd_agent_success(filled_state):
    agent = RPDAgent()
    agent.llm.generate = AsyncMock(
        return_value=(
            '{"sections": [{"title": "Основы ML", "topics": ["Тема 1"], "total_hours": 16, '
            '"competencies": ["ОПК-1"]}], "literature": {"main": ["Книга"], "additional": []}}'
        )
    )
    with patch("app.agents.rpd.retrieve_context", return_value=""):
        result = await agent.run(filled_state)

    assert "rpd" in result
    assert len(result["rpd"]["sections"]) == 1
    assert result["rpd"]["sections"][0]["title"] == "Основы ML"


@pytest.mark.asyncio
async def test_rpd_agent_llm_error(filled_state):
    agent = RPDAgent()
    agent.llm.generate = AsyncMock(side_effect=Exception("LLM down"))
    with patch("app.agents.rpd.retrieve_context", return_value=""):
        result = await agent.run(filled_state)

    assert result["rpd"]["sections"] == []
