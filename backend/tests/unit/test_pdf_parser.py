"""Unit tests for PDF parser."""
from unittest.mock import MagicMock, patch

import pytest

from app.agents.parser.pdf_parser import PDFExtractionError, PDFParser


@pytest.mark.asyncio
async def test_extract_returns_string(tmp_path):
    pdf_file = tmp_path / "dummy.pdf"
    pdf_file.write_bytes(b"%PDF-1.4\n%dummy")

    with patch("pdfplumber.open") as mock_open:
        mock_page = MagicMock()
        mock_page.extract_text.return_value = "John Doe\nSoftware Engineer"
        mock_open.return_value.__enter__.return_value.pages = [mock_page]
        result = await PDFParser.extract(str(pdf_file))
    assert "John Doe" in result


@pytest.mark.asyncio
async def test_extract_handles_error(tmp_path):
    pdf_file = tmp_path / "bad.pdf"
    pdf_file.write_bytes(b"not a real pdf")

    with patch("pdfplumber.open", side_effect=Exception("bad file")):
        with pytest.raises(PDFExtractionError):
            await PDFParser.extract(str(pdf_file))