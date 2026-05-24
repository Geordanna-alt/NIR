from pathlib import Path

from docx import Document as DocxDocument
from llama_index.core.schema import Document as LlamaDocument
from pptx import Presentation
from pypdf import PdfReader


def load_docx(file_path: Path) -> LlamaDocument:
    doc = DocxDocument(str(file_path))
    paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    content = "\n".join(paragraphs)
    return LlamaDocument(
        text=content,
        metadata={
            "source": file_path.name,
            "path": str(file_path),
            "doc_type": file_path.parent.name,
        },
    )


def load_pdf(file_path: Path) -> LlamaDocument:
    reader = PdfReader(str(file_path))
    pages = []
    for page in reader.pages:
        text = page.extract_text()
        if text:
            pages.append(text.strip())
    content = "\n\n".join(pages)
    return LlamaDocument(
        text=content,
        metadata={
            "source": file_path.name,
            "path": str(file_path),
            "doc_type": file_path.parent.name,
        },
    )


def load_pptx(file_path: Path) -> LlamaDocument:
    prs = Presentation(str(file_path))
    slides = []
    for slide in prs.slides:
        texts = []
        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text.strip():
                texts.append(shape.text.strip())
        if texts:
            slides.append("\n".join(texts))
    content = "\n\n---\n\n".join(slides)
    return LlamaDocument(
        text=content,
        metadata={
            "source": file_path.name,
            "path": str(file_path),
            "doc_type": file_path.parent.name,
        },
    )


def load_document(file_path: Path) -> LlamaDocument | None:
    suffix = file_path.suffix.lower()
    if suffix == ".docx":
        return load_docx(file_path)
    if suffix == ".pdf":
        return load_pdf(file_path)
    if suffix == ".pptx":
        return load_pptx(file_path)
    return None


def load_documents_from_dir(data_dir: Path) -> list[LlamaDocument]:
    documents: list[LlamaDocument] = []
    for ext in ("*.docx", "*.pdf", "*.pptx"):
        for path in data_dir.rglob(ext):
            doc = load_document(path)
            if doc:
                documents.append(doc)
    return documents
