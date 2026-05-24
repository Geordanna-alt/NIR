import uuid

from app.agents.orchestrator import GenerationOrchestrator
from app.schemas.generation import GenerationRequest, GenerationResponse


class GenerationService:
    def __init__(self) -> None:
        self.orchestrator = GenerationOrchestrator()
        self._results: dict[str, dict] = {}

    async def generate_full(self, request: GenerationRequest) -> GenerationResponse:
        request_id = str(uuid.uuid4())
        result = await self.orchestrator.run(request.model_dump())
        self._results[request_id] = result
        return GenerationResponse(
            request_id=request_id,
            status="completed",
            progress=1.0,
            result=result,
        )
