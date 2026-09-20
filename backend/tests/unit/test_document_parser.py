from unittest.mock import patch, MagicMock
import pytest
from app.services.document_parser import parse_document

def test_parse_document_parses_txt_file():
    text_content = "Hello, World!"
    assert parse_document(text_content.encode(), "text/plain") == text_content

def test_parse_document_parses_markdown_file():
    text_content = "Hello, World!"
    assert parse_document(text_content.encode(), "text/markdown") == text_content


def test_parse_document_parses_pdf_file():
    mock_page = MagicMock()
    mock_page.extract_text.return_value = "Hello, World!"

    with patch("app.services.document_parser.pypdf.PdfReader") as mock_reader:
        mock_reader.return_value.pages = [mock_page]
        
        result = parse_document(b"%PDF-fake-bytes", "application/pdf")

    assert result == "Hello, World!"
    
def test_parse_document_fails_for_unsupported_files():
    text_content = "Hello, World!"
    with pytest.raises(ValueError):
        parse_document(text_content.encode(), "image/png")