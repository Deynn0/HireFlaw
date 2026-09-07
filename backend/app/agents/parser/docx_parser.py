"""DOCX text extraction using python-docx."""

import asyncio

import structlog
from docx import Document

logger = structlog.get_logger(__name__)


class DocxParser:
    @staticmethod
    async def extract(file_path: str) -> str:
        """Extract text from a DOCX file asynchronously."""
        return await asyncio.to_thread(DocxParser._sync_extract, file_path)

    @staticmethod
    def _sync_extract(file_path: str) -> str:
        try:
            doc = Document(file_path)
            paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
            # Also extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        if cell.text.strip():
                            paragraphs.append(cell.text.strip())
            return "\n".join(paragraphs)
        except Exception as exc:
            logger.error("docx_extract_failed", path=file_path, error=str(exc))
            return ""
