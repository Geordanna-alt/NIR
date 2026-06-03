import logging

from fastapi import APIRouter

from app.schemas.generation import GenerationRequest, GenerationResponse
from app.services.generation_service import GenerationService

router = APIRouter()

_service = GenerationService()


@router.post("/full", response_model=GenerationResponse)
async def generate_full(request: GenerationRequest) -> GenerationResponse:
    try:
        return await _service.generate_full(request)
    except Exception as e:
        logging.exception("Full generation failed")
        return GenerationResponse(
            request_id="error",
            status="error",
            error=str(e),
        )


@router.post("/rpd", response_model=GenerationResponse)
async def generate_rpd(request: GenerationRequest) -> GenerationResponse:
    try:
        return await _service.generate_rpd_only(request)
    except Exception as e:
        logging.exception("RPD generation failed")
        return GenerationResponse(
            request_id="error",
            status="error",
            error=str(e),
        )
