from unittest.mock import AsyncMock, patch

import pytest


@pytest.fixture
def mock_llm():
    with patch("app.agents.normative.LLMClient") as mock_norm:
        with patch("app.agents.passport.LLMClient") as mock_pass:
            with patch("app.agents.rpd.LLMClient") as mock_rpd:
                with patch("app.agents.methods.LLMClient") as mock_meth:
                    with patch("app.agents.lecture.LLMClient") as mock_lect:
                        with patch("app.agents.practice.LLMClient") as mock_prac:
                            with patch("app.agents.qa.LLMClient") as mock_qa:
                                for m in (
                                    mock_norm,
                                    mock_pass,
                                    mock_rpd,
                                    mock_meth,
                                    mock_lect,
                                    mock_prac,
                                    mock_qa,
                                ):
                                    instance = m.return_value
                                    instance.generate = AsyncMock()
                                yield


@pytest.fixture
def base_state():
    return {
        "request": {
            "discipline_name": "Машинное обучение",
            "specialization": "09.03.01",
            "institute": "ИИТ",
            "department": "ВТ",
            "total_hours": 144,
            "lecture_hours": 32,
            "practice_hours": 32,
            "lab_hours": 16,
        },
        "normative_context": None,
        "passport": None,
        "rpd": None,
        "methods": None,
        "lecture": None,
        "practice": None,
        "validation_report": None,
        "retry_count": 0,
        "errors": [],
    }


@pytest.fixture
def filled_state():
    return {
        "request": {
            "discipline_name": "Машинное обучение",
            "specialization": "09.03.01",
            "institute": "ИИТ",
            "department": "ВТ",
            "total_hours": 144,
            "lecture_hours": 32,
            "practice_hours": 32,
            "lab_hours": 16,
        },
        "normative_context": {
            "constraints": ["ОПК-1", "ОПК-2"],
            "competency_rules": ["ПК-1"],
            "requirements": ["Знать основы ML"],
        },
        "passport": {
            "discipline_name": "Машинное обучение",
            "semester": 5,
            "total_hours": 144,
            "lecture_hours": 32,
            "practice_hours": 32,
            "lab_hours": 16,
            "self_study_hours": 64,
            "control_form": "экзамен",
            "competencies": ["ОПК-1", "ОПК-2"],
        },
        "rpd": {
            "sections": [
                {
                    "title": "Введение в ML",
                    "topics": ["Основы", "Типы задач"],
                    "total_hours": 16,
                    "competencies": ["ОПК-1"],
                }
            ],
            "literature": {"main": ["Книга 1"], "additional": ["Книга 2"]},
        },
        "methods": {
            "guidelines": ["Гайд 1"],
            "self_study_materials": ["Материал 1"],
            "recommendations": ["Рекомендация 1"],
        },
        "lecture": {
            "topics": [{"title": "Лекция 1", "duration_minutes": 90, "key_points": ["Точка 1"]}],
        },
        "practice": {
            "labs": [
                {
                    "title": "Лаб 1",
                    "objective": "Цель",
                    "tasks": ["Задача 1"],
                    "duration_minutes": 180,
                }
            ],
            "practice_tasks": ["Задание 1"],
            "grading_criteria": [
                {"competency": "ОПК-1", "form": "лаба", "criteria": ["К1"], "max_score": 100}
            ],
        },
        "validation_report": None,
        "retry_count": 0,
        "errors": [],
    }
