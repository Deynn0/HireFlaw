
"""Robust PDF text extraction with pdfplumber and pypdf fallback."""

import asyncio
from pathlib import Path

import structlog

logger = structlog.get_logger(__name__)

MAX_FILE_SIZE_MB = 15
MAX_PAGES = 30


class PDFExtractionError(Exception):
    """Raised when PDF text cannot be extracted."""


class PDFParser:

    @staticmethod
    async def extract(file_path: str) -> str:
        return await asyncio.to_thread(
            PDFParser._sync_extract, file_path
        )

    @staticmethod
    def _sync_extract(file_path: str) -> str:
        path = Path(file_path)

        # 1. Validate file
        if not path.exists() or not path.is_file():
            raise PDFExtractionError("PDF file does not exist")

        if path.stat().st_size == 0:
            raise PDFExtractionError("PDF file is empty")

        if path.stat().st_size > MAX_FILE_SIZE_MB * 1024 * 1024:
            raise PDFExtractionError("PDF file exceeds size limit")

        if path.suffix.lower() != ".pdf":
            raise PDFExtractionError("Invalid file extension")

        # 2. Extract text using pdfplumber
        page_texts = []

        try:
            import pdfplumber

            with pdfplumber.open(str(path)) as pdf:
                if len(pdf.pages) > MAX_PAGES:
                    raise PDFExtractionError("PDF has too many pages")

                for page_number, page in enumerate(pdf.pages, start=1):
                    try:
                        text = page.extract_text(
                            x_tolerance=2,
                            y_tolerance=2
                        )
                        page_texts.append(text or "")
                    except Exception as exc:
                        logger.warning(
                            "pdfplumber_page_failed",
                            page=page_number,
                            error=str(exc)
                        )
                        page_texts.append("")

        except PDFExtractionError:
            raise
        except Exception as exc:
            logger.warning(
                "pdfplumber_failed",
                error=str(exc)
            )

        # 3. Check whether all pages have usable text
        if page_texts and all(not text.strip() for text in page_texts):
            page_texts = []

        # 4. Use pypdf as fallback for missing pages
        try:
            import pypdf

            reader = pypdf.PdfReader(str(path))

            if reader.is_encrypted:
                if not reader.decrypt(""):
                    raise PDFExtractionError(
                        "PDF is password protected"
                    )

            if len(reader.pages) > MAX_PAGES:
                raise PDFExtractionError("PDF has too many pages")

            # If pdfplumber failed completely, prepare empty slots
            if not page_texts:
                page_texts = [""] * len(reader.pages)

            # Handle page count differences safely
            if len(page_texts) < len(reader.pages):
                page_texts.extend(
                    [""] * (len(reader.pages) - len(page_texts))
                )

            for index, pypdf_page in enumerate(reader.pages):
                if page_texts[index].strip():
                    continue

                try:
                    page_texts[index] = pypdf_page.extract_text() or ""
                except Exception as exc:
                    logger.warning(
                        "pypdf_page_failed",
                        page=index + 1,
                        error=str(exc)
                    )

        except PDFExtractionError:
            raise
        except Exception as exc:
            logger.error("pypdf_extract_failed", error=str(exc))

        # 5. Combine page text
        final_text = "\n\n".join(
            text for text in page_texts if text.strip()
        )

        # 6. Validate extraction result
        if not final_text.strip():
            raise PDFExtractionError(
                "No extractable text found. OCR may be required."
            )

        return final_text
