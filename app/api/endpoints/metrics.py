from fastapi import APIRouter

from app.llm import LLMClient

router = APIRouter()


@router.get("/metrics")
async def get_metrics() -> dict:
    return {"metrics": LLMClient.metrics.summary()}


@router.get("/metrics/records")
async def get_metrics_records(limit: int = 100) -> dict:
    records = LLMClient.metrics.dump_records()
    return {"records": records[-limit:]}


@router.post("/metrics/reset")
async def reset_metrics() -> dict:
    LLMClient.metrics.records.clear()
    return {"status": "ok"}
