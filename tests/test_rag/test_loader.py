from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest


@pytest.fixture
def docx_content():
    return [
        MagicMock(text="Параграф 1", style=None),
        MagicMock(text="", style=None),
        MagicMock(text="Параграф 2", style=None),
    ]


@patch("app.rag.loader.DocxDocument")
def test_load_docx(mock_docx, docx_content):
    mock_docx.return_value.paragraphs = docx_content
    from app.rag.loader import load_docx

    result = load_docx(Path("test.docx"))
    assert "Параграф 1" in result.text
    assert "Параграф 2" in result.text
    assert result.metadata["source"] == "test.docx"
    assert result.metadata["doc_type"] == ""


@patch("app.rag.loader.PdfReader")
def test_load_pdf(mock_pdf):
    mock_page_1 = MagicMock()
    mock_page_1.extract_text.return_value = "Страница 1"
    mock_page_2 = MagicMock()
    mock_page_2.extract_text.return_value = "Страница 2"
    mock_pdf.return_value.pages = [mock_page_1, mock_page_2]

    from app.rag.loader import load_pdf

    result = load_pdf(Path("test.pdf"))
    assert "Страница 1" in result.text
    assert "Страница 2" in result.text
    assert result.metadata["source"] == "test.pdf"
    assert result.metadata["doc_type"] == ""


@patch("app.rag.loader.Presentation")
def test_load_pptx(mock_pptx):
    mock_shape_1 = MagicMock(text="Слайд 1 текст")
    mock_slide_1 = MagicMock(shapes=[mock_shape_1])
    mock_pptx.return_value.slides = [mock_slide_1]

    from app.rag.loader import load_pptx

    result = load_pptx(Path("test.pptx"))
    assert "Слайд 1 текст" in result.text
    assert result.metadata["source"] == "test.pptx"


@patch("app.rag.loader.load_docx")
@patch("app.rag.loader.load_pdf")
@patch("app.rag.loader.load_pptx")
def test_load_document_dispatches_correctly(mock_pptx, mock_pdf, mock_docx):
    from app.rag.loader import load_document

    load_document(Path("test.docx"))
    mock_docx.assert_called_once()

    load_document(Path("test.pdf"))
    mock_pdf.assert_called_once()

    load_document(Path("test.pptx"))
    mock_pptx.assert_called_once()


def test_load_document_unsupported_returns_none():
    from app.rag.loader import load_document

    result = load_document(Path("test.txt"))
    assert result is None
