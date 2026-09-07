"""Unit tests for PDF parser."""
import pytest
from unittest.mock import patch, MagicMock
from app.agents.parser.pdf_parser import PDFParser

@pytest.mark.asyncio
async def test_extract_returns_string():
    with patch('pdfplumber.open') as mock_open:
        mock_page = MagicMock()
        mock_page.extract_text.return_value = 'John Doe\nSoftware Engineer'
        mock_open.return_value.__enter__.return_value.pages = [mock_page]
        result = await PDFParser.extract('dummy.pdf')
    assert 'John Doe' in result

@pytest.mark.asyncio
async def test_extract_handles_error():
    with patch('pdfplumber.open', side_effect=Exception('bad file')):
        result = await PDFParser.extract('bad.pdf')
    assert result == ''