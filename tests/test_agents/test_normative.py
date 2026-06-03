from unittest.mock import AsyncMock, patch

import pytest

from app.agents.normative import NormativeAgent


@pytest.mark.asyncio
async def test_normative_agent_success(base_state):
    agent = NormativeAgent()
    agent.llm.generate = AsyncMock(
        return_value=(
            '{"constraints": ["ОПК-1"], "competency_rules": ["ПК-1"], "requirements": ["Знать"], '
            '"recommended_hours": {"lecture": 32, "practice": 32, "self_study": 80}}'
        )
    )
    with patch("app.agents.normative.retrieve_context", return_value=""):
        result = await agent.run(base_state)

    assert "normative_context" in result
    assert result["normative_context"]["constraints"] == ["ОПК-1"]
    assert result["normative_context"]["competency_rules"] == ["ПК-1"]


@pytest.mark.asyncio
async def test_normative_agent_llm_error(base_state):
    agent = NormativeAgent()
    agent.llm.generate = AsyncMock(side_effect=Exception("LLM down"))
    with patch("app.agents.normative.retrieve_context", return_value=""):
        result = await agent.run(base_state)

    assert result["normative_context"] == {
        "constraints": [],
        "competency_rules": [],
        "requirements": [],
    }
