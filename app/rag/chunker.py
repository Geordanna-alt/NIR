from llama_index.core.embeddings import BaseEmbedding
from llama_index.core.node_parser import SemanticSplitterNodeParser
from llama_index.core.schema import BaseNode, Document

from app.config import settings


def chunk_document(
    document: Document,
    embed_model: BaseEmbedding,
) -> list[BaseNode]:
    parser = SemanticSplitterNodeParser(
        buffer_size=1,
        breakpoint_percentile_threshold=95,
        embed_model=embed_model,
    )
    nodes = parser.get_nodes_from_documents([document])
    return nodes


def chunk_documents(
    documents: list[Document],
    embed_model: BaseEmbedding,
) -> list[BaseNode]:
    all_nodes: list[BaseNode] = []
    for doc in documents:
        if len(doc.text) > settings.max_chunk_chars:
            continue
        nodes = chunk_document(doc, embed_model)
        all_nodes.extend(nodes)
    return all_nodes
