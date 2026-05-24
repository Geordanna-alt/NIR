import logging

from app.rag.embeddings import get_embedding_model
from app.rag.pipeline import RAGPipeline


def retrieve_context(query: str, top_k: int = 3) -> str:
    try:
        embed = get_embedding_model()
        pipeline = RAGPipeline(embed_model=embed)
        retriever = pipeline.get_retriever(similarity_top_k=top_k)
        nodes = retriever.retrieve(query)
        return "\n---\n".join(n.get_text() for n in nodes)
    except Exception as e:
        logging.warning("RAG retrieval failed for query '%s': %s", query, e)
        return ""
