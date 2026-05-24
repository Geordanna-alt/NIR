from fastapi import APIRouter

from app.schemas.generation import GenerationRequest, GenerationResponse

router = APIRouter()


@router.post("/full", response_model=GenerationResponse)
async def generate_full(request: GenerationRequest) -> GenerationResponse:
    return GenerationResponse(
        request_id="pending",
        status="not_implemented",
    )


@router.post("/rpd", response_model=GenerationResponse)
async def generate_rpd(request: GenerationRequest) -> GenerationResponse:
    return GenerationResponse(
        request_id="pending",
        status="not_implemented",
    )
