from unittest.mock import MagicMock, patch

import pytest
from llama_index.core.schema import Document


@pytest.fixture
def mock_embed_model():
    return MagicMock()


@patch("app.rag.chunker.SemanticSplitterNodeParser")
def test_chunk_document(mock_parser, mock_embed_model):
    mock_parser_instance = mock_parser.return_value
    mock_node = MagicMock()
    mock_node.get_text.return_value = "chunk text"
    mock_parser_instance.get_nodes_from_documents.return_value = [mock_node]

    from app.rag.chunker import chunk_document

    doc = Document(text="some long text " * 100)
    result = chunk_document(doc, mock_embed_model)

    assert len(result) == 1
    mock_parser.assert_called_once_with(
        buffer_size=1,
        breakpoint_percentile_threshold=95,
        embed_model=mock_embed_model,
    )
    mock_parser_instance.get_nodes_from_documents.assert_called_once_with([doc])


@patch("app.rag.chunker.SemanticSplitterNodeParser")
def test_chunk_documents_skips_large_docs(mock_parser, mock_embed_model):
    from app.config import settings
    from app.rag.chunker import chunk_documents

    large_doc = Document(text="x" * (settings.max_chunk_chars + 1))
    small_doc = Document(text="small text")

    mock_node = MagicMock()
    mock_parser_instance = mock_parser.return_value
    mock_parser_instance.get_nodes_from_documents.return_value = [mock_node]

    result = chunk_documents([large_doc, small_doc], mock_embed_model)

    assert len(result) == 1
    mock_parser_instance.get_nodes_from_documents.assert_called_once_with([small_doc])
