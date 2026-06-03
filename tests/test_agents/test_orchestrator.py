from unittest.mock import AsyncMock, patch

import pytest

from app.agents.orchestrator import GenerationOrchestrator


@pytest.mark.asyncio
async def test_orchestrator_runs():
    with (
        patch("app.agents.normative.LLMClient") as m_norm,
        patch("app.agents.passport.LLMClient") as m_pass,
        patch("app.agents.rpd.LLMClient") as m_rpd,
        patch("app.agents.methods.LLMClient") as m_meth,
        patch("app.agents.lecture.LLMClient") as m_lect,
        patch("app.agents.practice.LLMClient") as m_prac,
        patch("app.agents.qa.LLMClient") as m_qa,
    ):
        for m in (m_norm, m_pass, m_rpd, m_meth, m_lect, m_prac, m_qa):
            instance = m.return_value
            instance.generate = AsyncMock(return_value="{}")

        with (
            patch("app.agents.normative.retrieve_context", return_value=""),
            patch("app.agents.rpd.retrieve_context", return_value=""),
            patch("app.agents.lecture.retrieve_context", return_value=""),
            patch("app.agents.practice.retrieve_context", return_value=""),
        ):
            orchestrator = GenerationOrchestrator()
            result = await orchestrator.run(
                {
                    "discipline_name": "Машинное обучение",
                    "specialization": "09.03.01",
                    "institute": "ИИТ",
                    "department": "ВТ",
                }
            )

    assert "rpd" in result
    assert "passport" in result
    assert "validation_report" in result
    assert "lecture" in result
    assert "practice" in result
    assert "methods" in result
