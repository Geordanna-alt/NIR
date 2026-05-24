import logging
from pathlib import Path

from fastapi import APIRouter, UploadFile

from app.rag.embeddings import get_embedding_model
from app.rag.pipeline import RAGPipeline
from app.rag.loader import load_document

router = APIRouter()


@router.post("/ingest")
async def ingest_document(file: UploadFile) -> dict[str, str | int]:
    ext = Path(file.filename or "").suffix.lower()
    if ext not in (".docx", ".pdf", ".pptx"):
        return {"status": "error", "detail": f"Unsupported format: {ext}"}

    content = await file.read()
    tmp = Path(f"/tmp/{file.filename}")
    tmp.write_bytes(content)

    embed = get_embedding_model()
    pipeline = RAGPipeline(embed_model=embed)
    node_count = pipeline.ingest_document(tmp)
    tmp.unlink(missing_ok=True)

    return {"status": "ok", "chunks": node_count}


@router.post("/query")
async def query_rag(query: str, top_k: int = 5) -> dict[str, list[dict]]:
    try:
        embed = get_embedding_model()
        pipeline = RAGPipeline(embed_model=embed)
        retriever = pipeline.get_retriever(similarity_top_k=top_k)
        nodes = retriever.retrieve(query)
        results = [
            {
                "text": n.text[:500],
                "source": n.metadata.get("source", "?"),
                "score": round(float(n.score), 3) if n.score else 0.0,
            }
            for n in nodes
        ]
        return {"results": results}
    except Exception as e:
        logging.exception("RAG query failed")
        return {"results": [], "error": str(e)}
