from pathlib import Path

from llama_index.core import StorageContext, VectorStoreIndex
from llama_index.core.embeddings import BaseEmbedding
from llama_index.core.schema import Document

from app.rag.chunker import chunk_documents
from app.rag.loader import load_document
from app.rag.vectorstore import QdrantManager


class RAGPipeline:
    def __init__(self, embed_model: BaseEmbedding | None = None) -> None:
        self.qdrant = QdrantManager()
        self.embed_model = embed_model
        self._vector_store = self.qdrant.get_vector_store()
        self._index: VectorStoreIndex | None = None

    def ingest_document(self, file_path: Path) -> int:
        doc = load_document(file_path)
        if doc is None:
            return 0
        return self.ingest_documents([doc])

    def ingest_documents(self, documents: list[Document]) -> int:
        self.qdrant.create_collection()
        storage_context = StorageContext.from_defaults(
            vector_store=self._vector_store,
        )

        embed = self.embed_model
        nodes = chunk_documents(documents, embed)

        index = VectorStoreIndex(
            nodes=nodes,
            storage_context=storage_context,
            show_progress=True,
            embed_model=embed,
        )
        self._index = index
        return len(nodes)

    def get_retriever(self, similarity_top_k: int = 5):
        if self._index is None:
            self._index = VectorStoreIndex.from_vector_store(
                vector_store=self._vector_store,
                embed_model=self.embed_model,
            )
        return self._index.as_retriever(similarity_top_k=similarity_top_k)
