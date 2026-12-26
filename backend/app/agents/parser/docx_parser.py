
"""DOCX text extraction with robust error handling and normalization."""

import asyncio
import re
import zipfile
from pathlib import Path
from typing import Any

import structlog
from docx import Document
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.table import Table
from docx.text.paragraph import Paragraph

logger = structlog.get_logger(__name__)


class DocxParser:
    """Extract normalized text from DOCX documents."""

    @staticmethod
    async def extract(file_path: str) -> str:
        """
        Extract text asynchronously without blocking the event loop.

        Returns:
            Extracted text, or an empty string if extraction fails.
        """
        return await asyncio.to_thread(
            DocxParser._sync_extract, file_path
        )

    @staticmethod
    def _sync_extract(file_path: str) -> str:
        """Perform synchronous DOCX text extraction."""

        try:
            # 1. Validate file path
            if not file_path or not isinstance(file_path, str):
                logger.warning(
                    "docx_extract_invalid_path",
                    path=str(file_path),
                )
                return ""

            path = Path(file_path)

            if path.suffix.lower() != ".docx":
                logger.warning(
                    "docx_extract_unsupported_extension",
                    path=str(path),
                )
                return ""

            if not path.exists() or not path.is_file():
                logger.warning(
                    "docx_extract_file_not_found",
                    path=str(path),
                )
                return ""

            # 2. Validate DOCX ZIP structure
            if not zipfile.is_zipfile(path):
                logger.warning(
                    "docx_extract_invalid_file",
                    path=str(path),
                )
                return ""

            # 3. Open document
            doc = Document(str(path))

            extracted_parts: list[str] = []
            seen_cells: set[int] = set()

            # 4. Extract paragraphs and tables in document order
            DocxParser._extract_blocks(
                doc.element.body,
                doc,
                extracted_parts,
                seen_cells,
            )

            # 5. Extract headers and footers
            seen_parts: set[int] = set()

            for section in doc.sections:
                containers = (
                    section.header,
                    section.first_page_header,
                    section.even_page_header,
                    section.footer,
                    section.first_page_footer,
                    section.even_page_footer,
                )

                for container in containers:
                    element_id = id(container._element)

                    # Avoid processing the same inherited
                    # header/footer multiple times.
                    if element_id in seen_parts:
                        continue

                    seen_parts.add(element_id)

                    DocxParser._extract_blocks(
                        container._element,
                        container,
                        extracted_parts,
                        seen_cells,
                    )

            # 6. Combine and normalize extracted text
            result = "\n".join(
                part
                for part in extracted_parts
                if part.strip()
            )

            return DocxParser._normalize_text(result)

        except (PermissionError, OSError) as exc:
            logger.error(
                "docx_extract_file_error",
                path=str(file_path),
                error=str(exc),
            )
            return ""

        except (zipfile.BadZipFile, ValueError, TypeError) as exc:
            logger.error(
                "docx_extract_invalid_document",
                path=str(file_path),
                error=str(exc),
            )
            return ""

        except Exception as exc:
            logger.exception(
                "docx_extract_failed",
                path=str(file_path),
                error=str(exc),
            )
            return ""

    @staticmethod
    def _extract_blocks(
        element: Any,
        parent: Any,
        output: list[str],
        seen_cells: set[int],
    ) -> None:
        """
        Extract paragraphs and tables recursively.

        Maintains document order and supports nested tables.
        """

        for child in element.iterchildren():

            # Paragraph
            if isinstance(child, CT_P):
                paragraph = Paragraph(child, parent)

                text = paragraph.text

                if text.strip():
                    output.append(text)

            # Table
            elif isinstance(child, CT_Tbl):
                table = Table(child, parent)

                for row in table.rows:
                    for cell in row.cells:

                        # Merged cells can appear multiple times
                        # in row.cells. Process each XML cell once.
                        cell_id = id(cell._tc)

                        if cell_id in seen_cells:
                            continue

                        seen_cells.add(cell_id)

                        # Recursively extract cell content,
                        # including nested tables.
                        DocxParser._extract_blocks(
                            cell._tc,
                            cell,
                            output,
                            seen_cells,
                        )

    @staticmethod
    def _normalize_text(text: str) -> str:
        """
        Normalize whitespace while preserving paragraph boundaries.
        """

        if not text:
            return ""

        # Normalize line endings
        text = text.replace("\r\n", "\n")
        text = text.replace("\r", "\n")

        # Replace special spaces
        text = text.replace("\xa0", " ")

        # Remove zero-width spaces
        text = text.replace("\u200b", "")

        # Normalize horizontal whitespace
        text = re.sub(r"[ \t\f\v]+", " ", text)

        # Remove spaces around line breaks
        text = re.sub(r" *\n *", "\n", text)

        # Remove excessive blank lines (maximum one empty line)
        text = re.sub(r"\n{3,}", "\n\n", text)

        return text.strip()
