"""PDF text extraction using pdfplumber with OCR fallback."""

import asyncio
from pathlib import Path

import pdfplumber
import structlog

logger = structlog.get_logger(__name__)


class PDFParser:
    @staticmethod
    async def extract(file_path: str) -> str:
        """Extract text from a PDF file asynchronously."""
        return await asyncio.to_thread(PDFParser._sync_extract, file_path)

    @staticmethod
    def _sync_extract(file_path: str) -> str:
        text_parts = []
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text(x_tolerance=2, y_tolerance=2)
                    if page_text:
                        text_parts.append(page_text)
        except Exception as exc:
            logger.warning("pdf_extract_failed", path=file_path, error=str(exc))
            # TODO: OCR fallback via pytesseract
        return "\n\n".join(text_parts)
