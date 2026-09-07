"""PDF text extraction using pdfplumber with pypdf fallback."""

import asyncio
from pathlib import Path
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
            import pdfplumber
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text(x_tolerance=2, y_tolerance=2)
                    if page_text:
                        text_parts.append(page_text)
            if text_parts:
                return "\n\n".join(text_parts)
        except Exception as exc:
            logger.warning("pdfplumber_extract_failed", path=file_path, error=str(exc))

        try:
            import pypdf
            reader = pypdf.PdfReader(file_path)
            for page in reader.pages:
                t = page.extract_text()
                if t:
                    text_parts.append(t)
        except Exception as exc:
            logger.warning("pypdf_extract_failed", path=file_path, error=str(exc))

        return "\n\n".join(text_parts)

