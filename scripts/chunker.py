import logging
from pathlib import Path

from docx import Document
from llama_index.core.schema import Document as LlamaDocument


def load_docx_documents(data_dir: str):
    documents = []
    path_names = []
    paths = Path(data_dir).rglob("*.docx")
    for path in paths:
        try:
            doc = Document(path)
            full_text = []
            for paragraph in doc.paragraphs:
                text = paragraph.text.strip()
                if text:
                    full_text.append(text)
            content = "\n".join(full_text)
            llama_doc = LlamaDocument(
                text=content,
                metadata={
                    "source": str(path.name)
                }
            )
            documents.append(llama_doc)
            path_names.append(path.name)
            logging.info(
                f"Loaded: {path.name} "
                f"({len(content)} chars)"
            )
        except Exception as e:
            logging.info(f"ERROR: {path} -> {e}")

    return documents, path_names
