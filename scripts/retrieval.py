from ingest import MODEL_NAME
from llama_index.core import Settings, StorageContext, VectorStoreIndex
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from qdrant_manager import QdrantManager


def test_rag():

    # ==========================================
    # EMBEDDINGS
    # ==========================================

    embed_model = HuggingFaceEmbedding(
        model_name=MODEL_NAME
    )

    Settings.embed_model = embed_model

    # ==========================================
    # QDRANT
    # ==========================================

    qdrant = QdrantManager()

    vector_store = qdrant.get_vector_store()

    storage_context = StorageContext.from_defaults(
        vector_store=vector_store
    )

    # ==========================================
    # LOAD INDEX
    # ==========================================

    index = VectorStoreIndex.from_vector_store(
        vector_store=vector_store,
        embed_model=embed_model
    )

    # ==========================================
    # QUERY ENGINE
    # ==========================================

    query_engine = index.as_retriever(
        similarity_top_k=5
    )

    # ==========================================
    # QUERY
    # ==========================================

    query = "Что такое переобучение?"

    response = query_engine.retrieve(query)

    print("\nQUESTION:\n")
    print(query)

    print("\nANSWER:\n")
    for i, node in enumerate(response):
        print(str(i+1) + "th response\n\n\n")
        print(node.get_text())


if __name__ == "__main__":

    test_rag()
