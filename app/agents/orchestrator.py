import logging
from typing import Any, TypedDict

from langgraph.graph import END, StateGraph

from app.agents.base import BaseAgent
from app.agents.lecture import LectureAgent
from app.agents.methods import MethodsAgent
from app.agents.normative import NormativeAgent
from app.agents.passport import PassportAgent
from app.agents.practice import PracticeAgent
from app.agents.qa import QAAgent
from app.agents.rpd import RPDAgent


class GenerationState(TypedDict):
    request: dict[str, Any]
    normative_context: dict[str, Any] | None
    passport: dict[str, Any] | None
    rpd: dict[str, Any] | None
    methods: dict[str, Any] | None
    lecture: dict[str, Any] | None
    practice: dict[str, Any] | None
    validation_report: dict[str, Any] | None
    retry_count: int
    errors: list[str]


class GenerationOrchestrator:
    def __init__(self) -> None:
        self.agents: dict[str, BaseAgent] = {
            "normative": NormativeAgent(),
            "passport": PassportAgent(),
            "rpd": RPDAgent(),
            "methods": MethodsAgent(),
            "lecture": LectureAgent(),
            "practice": PracticeAgent(),
            "qa": QAAgent(),
        }
        self._graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        workflow = StateGraph(GenerationState)

        for name, agent in self.agents.items():
            workflow.add_node(name, self._make_agent_node(name, agent))

        workflow.add_node("done", lambda s: s)

        workflow.set_entry_point("normative")
        workflow.add_edge("normative", "passport")
        workflow.add_edge("passport", "rpd")
        workflow.add_edge("rpd", "methods")
        workflow.add_edge("methods", "lecture")
        workflow.add_edge("lecture", "practice")
        workflow.add_edge("practice", "qa")

        def should_continue(state: GenerationState) -> str:
            report = state.get("validation_report")
            if report and not report.get("valid") and state.get("retry_count", 0) < 3:
                return "normative"
            return "done"

        workflow.add_conditional_edges("qa", should_continue)
        workflow.add_edge("done", END)

        return workflow.compile()

    def _make_agent_node(self, name: str, agent: BaseAgent):
        async def node(state: GenerationState) -> GenerationState:
            try:
                result = await agent.run(state)
                state.update(result)
            except Exception as e:
                logging.exception("Agent '%s' failed", name)
                state.setdefault("errors", []).append(f"{name}: {e}")
            return state

        return node

    async def run(self, request: dict[str, Any]) -> dict[str, Any]:
        initial_state: GenerationState = {
            "request": request,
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
        result = await self._graph.ainvoke(initial_state)
        return result
