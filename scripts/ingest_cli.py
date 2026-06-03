"""CLI entrypoint for document ingestion into Qdrant."""

import argparse
from pathlib import Path

from app.config import settings
from app.logging_config import setup_logging
from app.rag.embeddings import get_embedding_model
from app.rag.loader import load_documents_from_dir
from app.rag.pipeline import RAGPipeline


def main() -> None:
    setup_logging()

    parser = argparse.ArgumentParser(description="Ingest documents into Qdrant")
    parser.add_argument(
        "--data-dir",
        type=str,
        default=str(settings.data_dir),
        help="Path to data directory",
    )
    args = parser.parse_args()

    data_dir = Path(args.data_dir)
    if not data_dir.exists():
        print(f"Data directory not found: {data_dir}")
        return

    embed_model = get_embedding_model()
    pipeline = RAGPipeline(embed_model=embed_model)

    documents = load_documents_from_dir(data_dir)
    if not documents:
        print("No documents found")
        return

    print(f"Loaded {len(documents)} documents")
    node_count = pipeline.ingest_documents(documents)
    print(f"Ingested {node_count} chunks into Qdrant")


if __name__ == "__main__":
    main()
