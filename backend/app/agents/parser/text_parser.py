
"""Robust plain-text resume extraction and normalization."""

import asyncio
import codecs
import re
import unicodedata
from pathlib import Path

import structlog

logger = structlog.get_logger(__name__)

# Configuration
MAX_FILE_SIZE_MB = 10
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024

ALLOWED_EXTENSIONS = {".txt", ".text"}

# Common encodings supported by text resumes
SUPPORTED_ENCODINGS = (
    "utf-8-sig",
    "utf-8",
    "utf-16",
    "utf-16-le",
    "utf-16-be",
    "cp1252",
    "latin-1",
)


class TextExtractionError(Exception):
    """Raised when text extraction fails."""


class TextParser:

    @staticmethod
    async def extract(file_path: str) -> str:
        """Extract and normalize plain-text files asynchronously."""

        return await asyncio.to_thread(
            TextParser._sync_extract,
            file_path
        )

    @staticmethod
    def _sync_extract(file_path: str) -> str:
        """Read, validate, decode and normalize a text file."""

        # 1. Validate file path
        if not file_path or not file_path.strip():
            raise TextExtractionError("File path cannot be empty")

        path = Path(file_path)

        if not path.exists():
            raise TextExtractionError("File does not exist")

        if not path.is_file():
            raise TextExtractionError("Path is not a file")

        # 2. Validate extension
        if path.suffix.lower() not in ALLOWED_EXTENSIONS:
            raise TextExtractionError(
                f"Unsupported file extension: {path.suffix}"
            )

        # 3. Validate file size
        file_size = path.stat().st_size

        if file_size == 0:
            raise TextExtractionError("Text file is empty")

        if file_size > MAX_FILE_SIZE_BYTES:
            raise TextExtractionError(
                f"File exceeds {MAX_FILE_SIZE_MB} MB limit"
            )

        # 4. Read file bytes
        try:
            raw_bytes = path.read_bytes()
        except OSError as exc:
            logger.error(
                "text_file_read_failed",
                path=str(path),
                error=str(exc)
            )
            raise TextExtractionError(
                "Unable to read text file"
            ) from exc

        # 5. Detect and decode encoding
        text = TextParser._decode_text(raw_bytes)

        # 6. Validate decoded content
        if not text or not text.strip():
            raise TextExtractionError(
                "No readable text found in file"
            )

        # Reject binary-like content
        if "\x00" in text:
            raise TextExtractionError(
                "File appears to contain binary data"
            )

        # 7. Normalize text
        text = TextParser._normalize(text)

        # 8. Final validation
        if not text:
            raise TextExtractionError(
                "No text available after normalization"
            )

        logger.info(
            "text_extraction_success",
            path=str(path),
            characters=len(text),
            file_size=file_size
        )

        return text

    @staticmethod
    def _decode_text(raw_bytes: bytes) -> str:
        """Decode bytes using common text encodings."""

        # Detect UTF BOM (Byte Order Mark)
        encodings: tuple[str, ...]
        if raw_bytes.startswith(codecs.BOM_UTF8):
            encodings = ("utf-8-sig",)
        elif raw_bytes.startswith(
            (codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)
        ):
            encodings = ("utf-16",)
        else:
            encodings = SUPPORTED_ENCODINGS

        for encoding in encodings:
            try:
                return raw_bytes.decode(
                    encoding,
                    errors="strict"
                )
            except (UnicodeDecodeError, UnicodeError):
                continue

        # Last-resort decoding
        logger.warning("encoding_fallback_used")

        return raw_bytes.decode(
            "utf-8",
            errors="replace"
        )

    @staticmethod
    def _normalize(text: str) -> str:
        """Normalize text while preserving resume structure."""

        # 1. Normalize Unicode characters
        text = unicodedata.normalize("NFC", text)

        # 2. Standardize line endings
        text = text.replace("\r\n", "\n")
        text = text.replace("\r", "\n")

        # 3. Remove null and unwanted control characters
        text = "".join(
            char for char in text
            if char in "\n\t" or not unicodedata.category(char).startswith("C")
        )

        # 4. Replace non-breaking spaces
        text = text.replace("\u00a0", " ")

        # 5. Remove trailing spaces from each line
        lines = [
            line.rstrip()
            for line in text.split("\n")
        ]

        text = "\n".join(lines)

        # 6. Normalize spaces and tabs
        text = re.sub(r"[ \t]+", " ", text)

        # 7. Limit excessive blank lines
        text = re.sub(r"\n{3,}", "\n\n", text)

        # 8. Remove leading/trailing whitespace
        text = text.strip()

        return text
