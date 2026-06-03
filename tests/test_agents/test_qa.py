from unittest.mock import AsyncMock

import pytest

from app.agents.qa import QAAgent


@pytest.mark.asyncio
async def test_qa_agent_valid(filled_state):
    agent = QAAgent()
    agent.llm.generate = AsyncMock(
        return_value=('{"valid": true, "errors": [], "warnings": [], "recommendations": []}')
    )
    result = await agent.run(filled_state)

    assert result["validation_report"]["valid"] is True
    assert result["retry_count"] == 0


@pytest.mark.asyncio
async def test_qa_agent_invalid(filled_state):
    agent = QAAgent()
    agent.llm.generate = AsyncMock(
        return_value=(
            '{"valid": false, "errors": ["Нет лекций"],'
            ' "warnings": [], "recommendations": ["Добавить"]}'
        )
    )
    result = await agent.run(filled_state)

    assert result["validation_report"]["valid"] is False
    assert result["retry_count"] == 1


@pytest.mark.asyncio
async def test_qa_agent_llm_error(filled_state):
    agent = QAAgent()
    agent.llm.generate = AsyncMock(side_effect=Exception("LLM down"))
    result = await agent.run(filled_state)

    assert result["validation_report"]["valid"] is True
    assert result["retry_count"] == 0
