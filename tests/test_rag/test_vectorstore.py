from unittest.mock import patch

import pytest


@pytest.fixture
def mock_qdrant_client():
    with patch("app.rag.vectorstore.QdrantClient") as mc:
        instance = mc.return_value
        instance.collection_exists.return_value = False
        yield mc, instance


def test_qdrant_manager_init(mock_qdrant_client):
    mc, _ = mock_qdrant_client

    from app.rag.vectorstore import QdrantManager

    mgr = QdrantManager()

    from app.config import settings

    mc.assert_called_once_with(
        host=settings.qdrant_host,
        port=settings.qdrant_port,
    )
    assert mgr.client is mc.return_value


def test_create_collection_new(mock_qdrant_client):
    _, instance = mock_qdrant_client

    from app.rag.vectorstore import QdrantManager

    mgr = QdrantManager()
    mgr.create_collection()

    instance.collection_exists.assert_called_once()
    instance.create_collection.assert_called_once()


def test_create_collection_exists(mock_qdrant_client):
    _, instance = mock_qdrant_client
    instance.collection_exists.return_value = True

    from app.rag.vectorstore import QdrantManager

    mgr = QdrantManager()
    mgr.create_collection()

    instance.create_collection.assert_not_called()


def test_delete_collection(mock_qdrant_client):
    _, instance = mock_qdrant_client
    instance.collection_exists.return_value = True

    from app.rag.vectorstore import QdrantManager

    mgr = QdrantManager()
    mgr.delete_collection()

    instance.delete_collection.assert_called_once()


def test_count_points(mock_qdrant_client):
    _, instance = mock_qdrant_client
    instance.count.return_value.count = 42

    from app.rag.vectorstore import QdrantManager

    mgr = QdrantManager()
    assert mgr.count_points() == 42
