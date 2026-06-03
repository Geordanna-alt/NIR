from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest


@pytest.fixture
def mock_qdrant():
    with patch("app.rag.pipeline.QdrantManager") as mq:
        instance = mq.return_value
        instance.get_vector_store.return_value = MagicMock()
        yield instance


@pytest.fixture
def mock_embed_model():
    return MagicMock()


@patch("app.rag.pipeline.VectorStoreIndex")
@patch("app.rag.pipeline.chunk_documents")
@patch("app.rag.pipeline.load_document")
def test_ingest_document(mock_load, mock_chunk, mock_vsi, mock_embed_model, mock_qdrant):
    mock_doc = MagicMock()
    mock_load.return_value = mock_doc
    mock_node = MagicMock()
    mock_chunk.return_value = [mock_node]

    from app.rag.pipeline import RAGPipeline

    pipeline = RAGPipeline(embed_model=mock_embed_model)
    count = pipeline.ingest_document(Path("test.docx"))

    assert count == 1
    mock_load.assert_called_once_with(Path("test.docx"))
    mock_chunk.assert_called_once_with([mock_doc], mock_embed_model)
    mock_vsi.assert_called_once()


@patch("app.rag.pipeline.VectorStoreIndex")
@patch("app.rag.pipeline.chunk_documents")
@patch("app.rag.pipeline.load_document")
def test_ingest_document_skips_none(mock_load, mock_chunk, mock_vsi, mock_embed_model, mock_qdrant):
    mock_load.return_value = None

    from app.rag.pipeline import RAGPipeline

    pipeline = RAGPipeline(embed_model=mock_embed_model)
    count = pipeline.ingest_document(Path("test.unsupported"))

    assert count == 0
    mock_chunk.assert_not_called()
    mock_vsi.assert_not_called()


@patch("app.rag.pipeline.VectorStoreIndex")
def test_get_retriever_creates_index_if_missing(mock_vsi, mock_embed_model, mock_qdrant):
    mock_retriever = MagicMock()
    mock_vsi.from_vector_store.return_value.as_retriever.return_value = mock_retriever

    from app.rag.pipeline import RAGPipeline

    pipeline = RAGPipeline(embed_model=mock_embed_model)
    retriever = pipeline.get_retriever()

    assert retriever is mock_retriever
    mock_vsi.from_vector_store.assert_called_once()


@patch("app.rag.pipeline.VectorStoreIndex")
def test_get_retriever_reuses_existing_index(mock_vsi, mock_embed_model, mock_qdrant):
    from app.rag.pipeline import RAGPipeline

    pipeline = RAGPipeline(embed_model=mock_embed_model)
    pipeline._index = MagicMock()
    pipeline.get_retriever()

    mock_vsi.from_vector_store.assert_not_called()
