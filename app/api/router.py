from fastapi import APIRouter

from app.api.endpoints import generation, health, metrics, rag

router = APIRouter(prefix="/api/v1")
router.include_router(health.router, tags=["health"])
router.include_router(generation.router, prefix="/generate", tags=["generation"])
router.include_router(rag.router, prefix="/rag", tags=["rag"])
router.include_router(metrics.router, tags=["metrics"])
