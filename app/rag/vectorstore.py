import logging

from llama_index.vector_stores.qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams

from app.config import settings


class QdrantManager:
    def __init__(self) -> None:
        self.client = QdrantClient(
            host=settings.qdrant_host,
            port=settings.qdrant_port,
        )

    def create_collection(self) -> None:
        exists = self.client.collection_exists(settings.collection_name)
        if exists:
            logging.info("Collection '%s' already exists", settings.collection_name)
            return
        self.client.create_collection(
            collection_name=settings.collection_name,
            vectors_config=VectorParams(
                size=settings.embedding_dimension,
                distance=Distance.COSINE,
            ),
        )
        logging.info("Collection '%s' created", settings.collection_name)

    def delete_collection(self) -> None:
        if not self.client.collection_exists(settings.collection_name):
            logging.info("Collection does not exist")
            return
        self.client.delete_collection(collection_name=settings.collection_name)
        logging.info("Collection deleted")

    def count_points(self) -> int:
        result = self.client.count(collection_name=settings.collection_name)
        return result.count

    def get_vector_store(self) -> QdrantVectorStore:
        return QdrantVectorStore(
            client=self.client,
            collection_name=settings.collection_name,
        )
