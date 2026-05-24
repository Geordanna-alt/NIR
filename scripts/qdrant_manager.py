import logging

from llama_index.vector_stores.qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

COLLECTION_NAME = "education_docs"


class QdrantManager:

    def __init__(
        self,
        host="localhost",
        port=6333
    ):

        self.client = QdrantClient(
            host=host,
            port=port
        )

    def create_collection(
        self,
        vector_size: int
    ):

        exists = self.client.collection_exists(
            COLLECTION_NAME
        )

        if exists:
            logging.info(
                f"Collection "
                f"'{COLLECTION_NAME}' already exists"
            )
            return

        self.client.create_collection(
            collection_name=COLLECTION_NAME,

            vectors_config=VectorParams(
                size=vector_size,
                distance=Distance.COSINE
            )
        )

        logging.info(
            f"Collection "
            f"'{COLLECTION_NAME}' created"
        )

    def delete_collection(self):

        exists = self.client.collection_exists(
            COLLECTION_NAME
        )

        if not exists:

            logging.info("Collection does not exist")

            return

        self.client.delete_collection(
            collection_name=COLLECTION_NAME
        )

        logging.info("Collection deleted")

    def count_points(self):

        count = self.client.count(
            collection_name=COLLECTION_NAME
        )

        return count.count

    def get_vector_store(self):

        return QdrantVectorStore(
            client=self.client,
            collection_name=COLLECTION_NAME
        )

    def show_collections(self):

        collections = self.client.get_collections()

        logging.info("\nCOLLECTIONS:\n")

        for collection in collections.collections:

            logging.info(collection.name)
