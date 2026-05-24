from chunker import load_docx_documents
from llama_index.core import Settings, VectorStoreIndex
from llama_index.core.node_parser import SemanticSplitterNodeParser
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from qdrant_manager import QdrantManager

MODEL_NAME = "intfloat/multilingual-e5-small"

CHUNK_SIZE = 400
CHUNK_OVERLAP = 50

MAX_CHARS = 200_000



def ingest():
    embed_model = HuggingFaceEmbedding(
        model_name=MODEL_NAME
    )

    Settings.embed_model = embed_model

    print(f"Embedding model: {MODEL_NAME}")

    Settings.chunk_size = CHUNK_SIZE
    Settings.chunk_overlap = CHUNK_OVERLAP

    parser = SemanticSplitterNodeParser(
        buffer_size=1,
        breakpoint_percentile_threshold=95,
        embed_model=embed_model
    )

    print(
        f"Chunk settings: "
        f"{CHUNK_SIZE}/{CHUNK_OVERLAP}"
    )

    qdrant = QdrantManager()

    qdrant.create_collection(
        vector_size=384
    )

    vector_store = qdrant.get_vector_store()

    print("Qdrant initialized!")


    documents, path_names = load_docx_documents(
        data_dir="./data"
    )

    print(f"Loaded {len(documents)} documents")

    filtered_documents = []

    for i, doc in enumerate(documents):
        text_length = len(doc.text)
        file_name = path_names[i]
        print(
            f"{file_name}: "
            f"{text_length} chars"
        )
        if text_length > MAX_CHARS:
            print(
                f"SKIPPED HUGE DOC: "
                f"{file_name}"
            )
            continue
        doc.metadata["source"] = file_name
        filtered_documents.append(doc)
    documents = filtered_documents
    print(
        f"Filtered docs count: "
        f"{len(documents)}"
    )
    nodes = parser.get_nodes_from_documents(
        documents
    )
    print(f"TOTAL CHUNKS: {len(nodes)}")
    for i, node in enumerate(nodes[:3]):
        print("\n" + "=" * 80)
        print(f"CHUNK {i}")
        print("=" * 80)
        print(node.text[:1000])

    from llama_index.core import StorageContext

    storage_context = StorageContext.from_defaults(
        vector_store=vector_store
    )

    index = VectorStoreIndex(
        nodes = nodes,
        storage_context=storage_context,
        show_progress=True
    )

    print("\nDocuments indexed successfully!")

    qdrant.show_collections()

    print(
        f"\nPOINTS COUNT: "
        f"{qdrant.count_points()}"
    )

if __name__ == "__main__":

    ingest()
