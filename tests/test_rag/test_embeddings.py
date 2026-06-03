from unittest.mock import patch


@patch("app.rag.embeddings.HuggingFaceEmbedding")
def test_get_embedding_model(mock_embedding):
    mock_embedding.return_value = "mock_model"

    from app.rag.embeddings import get_embedding_model

    result = get_embedding_model()
    assert result == "mock_model"

    from app.config import settings

    mock_embedding.assert_called_once_with(model_name=settings.embedding_model)


@patch("app.rag.embeddings.HuggingFaceEmbedding")
def test_embedding_model_is_cached(mock_embedding):
    mock_embedding.return_value = "cached_model"

    from app.rag.embeddings import get_embedding_model

    get_embedding_model.cache_clear()
    r1 = get_embedding_model()
    r2 = get_embedding_model()
    assert r1 == r2
    mock_embedding.assert_called_once()
