from unittest.mock import AsyncMock

import pytest

from app.agents.methods import MethodsAgent


@pytest.mark.asyncio
async def test_methods_agent_success(filled_state):
    agent = MethodsAgent()
    agent.llm.generate = AsyncMock(
        return_value=(
            '{"guidelines": ["Гайд 1"], "self_study_materials": ["Материал 1"], '
            '"recommendations": ["Рек 1"]}'
        )
    )
    result = await agent.run(filled_state)

    assert result["methods"]["guidelines"] == ["Гайд 1"]
    assert len(result["methods"]["recommendations"]) == 1


@pytest.mark.asyncio
async def test_methods_agent_llm_error(filled_state):
    agent = MethodsAgent()
    agent.llm.generate = AsyncMock(side_effect=Exception("LLM down"))
    result = await agent.run(filled_state)

    assert result["methods"]["guidelines"] == []
    assert result["methods"]["recommendations"] == []
