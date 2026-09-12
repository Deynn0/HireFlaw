"""Comprehensive file security and integrity validator for resume uploads.

Performs deterministic multi-layer verification:
1. Extension check (path traversal defense, extension whitelist, double-extension detection)
2. MIME/type check (content-type alignment and validation)
3. Magic-byte check (file signature verification and executable rejection)
4. Size check (empty file, min-size thresholds, and max file size limits)
5. Malformed file checks (structural validation for PDF, DOCX/ZIP, DOC, and TXT)
6. Potentially dangerous content checks (PDF scripts/launches, DOCX macros/XXE/embeddings, TXT scripts)
"""

import io
import mimetypes
import os
from pathlib import Path
import re
from typing import Any, Dict, List, Optional, Set, Tuple
import zipfile

from fastapi import HTTPException, status
import structlog

from app.config.settings import settings

logger = structlog.get_logger(__name__)


# =====================================================================
# Security Exceptions
# =====================================================================

class FileSecurityError(HTTPException):
    """Base exception for file security and validation failures."""

    def __init__(
        self,
        detail: str,
        status_code: int = status.HTTP_400_BAD_REQUEST,
        code: str = "FILE_SECURITY_ERROR",
    ):
        self.code = code
        super().__init__(status_code=status_code, detail=detail)


# HTTP 413 compatibility
HTTP_413 = getattr(status, "HTTP_413_CONTENT_TOO_LARGE", 413)


class FileSizeError(FileSecurityError):
    """Raised when file size is zero or exceeds allowable limits."""

    def __init__(self, detail: str):
        super().__init__(
            detail=detail,
            status_code=HTTP_413,
            code="FILE_SIZE_ERROR",
        )


class FileFormatError(FileSecurityError):
    """Raised when file extension or media type is unsupported or mismatched."""

    def __init__(self, detail: str):
        super().__init__(
            detail=detail,
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            code="UNSUPPORTED_FILE_FORMAT",
        )


class MalformedFileError(FileSecurityError):
    """Raised when file structure is corrupted, truncated, or syntactically invalid."""

    def __init__(self, detail: str):
        super().__init__(
            detail=detail,
            status_code=status.HTTP_400_BAD_REQUEST,
            code="MALFORMED_FILE",
        )


class DangerousContentError(FileSecurityError):
    """Raised when active payloads, macros, exploits, or injection vectors are detected."""

    def __init__(self, detail: str):
        super().__init__(
            detail=detail,
            status_code=status.HTTP_400_BAD_REQUEST,
            code="DANGEROUS_CONTENT_DETECTED",
        )


# =====================================================================
# Configuration Defaults & Signatures
# =====================================================================

DEFAULT_ALLOWED_EXTENSIONS: Set[str] = {"pdf", "docx", "doc", "txt"}

DEFAULT_ALLOWED_MIME_TYPES: Set[str] = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "application/msword",
    "application/x-msword",
    "application/vnd.ms-office",
    "text/plain",
    "text/markdown",
    "text/csv",
    "application/octet-stream",
}

# Blocked dangerous/executable extensions
BLOCKED_EXTENSIONS: Set[str] = {
    "exe", "bat", "cmd", "sh", "bash", "ps1", "vbs", "vbe", "js", "jse",
    "wsf", "wsh", "msc", "scr", "pif", "com", "jar", "dll", "so", "dylib",
    "py", "pl", "rb", "php", "asp", "aspx", "jsp", "cgi", "hta", "cpl",
}

# Known executable and dangerous binary magic signatures to block unconditionally
DANGEROUS_MAGIC_SIGNATURES: List[Tuple[bytes, str]] = [
    (b"MZ", "DOS/Windows PE Executable (.exe, .dll, .sys)"),
    (b"\x7fELF", "Linux ELF Executable"),
    (b"\xca\xfe\xba\xbe", "Java Class or Mach-O Fat Binary"),
    (b"\xfe\xed\xfa\xce", "Mach-O 32-bit Binary"),
    (b"\xfe\xed\xfa\xcf", "Mach-O 64-bit Binary"),
    (b"\xce\xfa\xed\xfe", "Mach-O 32-bit Binary (Reverse)"),
    (b"\xcf\xfa\xed\xfe", "Mach-O 64-bit Binary (Reverse)"),
    (b"Rar!\x1a\x07", "RAR Archive"),
    (b"7z\xbc\xaf\x27\x1c", "7-Zip Archive"),
    (b"\x4c\x00\x00\x00\x01\x14\x02\x00", "Windows Shell Link (.lnk)"),
    (b"#!\x2f", "Unix Shell Script Shebang"),
]

# PDF exploit patterns targeting action dictionaries, scripting, and execution
PDF_DANGEROUS_PATTERNS = [
    (re.compile(rb"/(?:JavaScript|JS)\s*[<\[\(/]", re.IGNORECASE), "Embedded PDF JavaScript action"),
    (re.compile(rb"/Type\s*/Action\s*/S\s*/(?:JavaScript|Launch)", re.IGNORECASE), "Executable action or launch"),
    (re.compile(rb"/Launch\s*[<\[\(/]", re.IGNORECASE), "External process launch instruction"),
    (re.compile(rb"/(?:EmbeddedFiles|EmbeddedFile)\s*[<\[\(/]", re.IGNORECASE), "Embedded executable attachment"),
    (re.compile(rb"/URI\s*\(\s*(?:javascript:|file:|data:text/html|vbscript:)", re.IGNORECASE), "Dangerous URI scheme in action"),
    (re.compile(rb"/(?:SubmitForm|ImportData)\s*[<\[\(/]", re.IGNORECASE), "Remote form submission / data exfiltration"),
]

# TXT injection patterns
TXT_DANGEROUS_PATTERNS = [
    (re.compile(r"<\s*script\b[^>]*>", re.IGNORECASE), "Embedded HTML/JavaScript script tag"),
    (re.compile(r"<\s*iframe\b[^>]*>", re.IGNORECASE), "Embedded HTML iframe element"),
    (re.compile(r"javascript\s*:\s*[a-z0-9_]+\(", re.IGNORECASE), "JavaScript pseudo-protocol payload"),
    (re.compile(r"<\s*object\b[^>]*>", re.IGNORECASE), "Embedded HTML object element"),
    (re.compile(r"<\s*embed\b[^>]*>", re.IGNORECASE), "Embedded HTML embed element"),
]


# =====================================================================
# Main FileSecurityValidator
# =====================================================================

class FileSecurityValidator:
    """Enterprise file security validator for uploaded resume documents.

    Applies comprehensive security gates before files enter parsing or ML pipelines.
    """

    @staticmethod
    def validate_extension(
        filename: str,
        allowed_extensions: Optional[Set[str]] = None,
    ) -> str:
        """Validate filename against path traversal, blocked extensions, and allowed formats."""
        if not filename or not isinstance(filename, str):
            raise FileFormatError("Filename is missing or invalid.")

        # 1. Null byte check
        if "\x00" in filename:
            raise FileSecurityError("Invalid filename: null byte injection detected.")

        # 2. Path traversal check
        normalized_filename = filename.replace("\\", "/")
        clean_basename = os.path.basename(normalized_filename)

        if ".." in normalized_filename or clean_basename != filename.strip():
            if ".." in normalized_filename:
                raise FileSecurityError(f"Directory traversal detected in filename: '{filename}'.")

        # 3. Extract and sanitize extension
        path = Path(clean_basename)
        ext = path.suffix.lower().lstrip(".")
        if not ext:
            raise FileFormatError(f"Filename '{clean_basename}' lacks a valid file extension.")

        # 4. Check for dangerous double extensions (e.g. resume.pdf.exe)
        parts = clean_basename.lower().split(".")
        if len(parts) > 2:
            inner_extensions = set(parts[1:-1])
            for blocked in BLOCKED_EXTENSIONS:
                if blocked in inner_extensions or ext == blocked:
                    raise DangerousContentError(
                        f"Potentially dangerous executable extension detected: '.{blocked}' in '{clean_basename}'."
                    )

        if ext in BLOCKED_EXTENSIONS:
            raise DangerousContentError(
                f"Blocked dangerous executable extension: '.{ext}' in '{clean_basename}'."
            )

        # 5. Check against allowed extension whitelist
        allowed = allowed_extensions or DEFAULT_ALLOWED_EXTENSIONS
        if ext not in allowed:
            raise FileFormatError(
                f"Unsupported file extension '.{ext}'. Allowed formats: {', '.join(sorted(allowed))}."
            )

        return ext

    @staticmethod
    def validate_size(
        file_bytes: bytes,
        max_size_bytes: Optional[int] = None,
        min_size_bytes: int = 1,
    ) -> int:
        """Validate byte size against empty files, minimum format bounds, and maximum limit."""
        size = len(file_bytes)

        if size == 0:
            raise FileSizeError("Uploaded resume file is completely empty (0 bytes).")

        if size < min_size_bytes:
            raise FileSizeError(f"File size ({size} bytes) is below minimum threshold of {min_size_bytes} bytes.")

        max_limit = max_size_bytes or (settings.MAX_FILE_SIZE_MB * 1024 * 1024)
        if size > max_limit:
            mb = size / (1024 * 1024)
            limit_mb = max_limit / (1024 * 1024)
            raise FileSizeError(
                f"File size ({mb:.2f} MB) exceeds maximum allowed limit of {limit_mb:.0f} MB."
            )

        return size

    @staticmethod
    def validate_magic_bytes(file_bytes: bytes, expected_extension: str) -> str:
        """Verify binary magic bytes, block known dangerous signatures, and cross-validate."""
        # 1. Reject known dangerous executable / archive magic signatures
        for sig, description in DANGEROUS_MAGIC_SIGNATURES:
            if file_bytes.startswith(sig):
                raise DangerousContentError(
                    f"Dangerous executable signature detected: {description}."
                )

        # 2. Format-specific magic signature verification
        if expected_extension == "pdf":
            # PDF spec permits up to 1024 bytes of leading comments/whitespace before %PDF-
            header_window = file_bytes[:1024]
            if b"%PDF-" not in header_window:
                raise MalformedFileError(
                    "File has .pdf extension but lacks standard '%PDF-' magic header."
                )
            return "pdf"

        if expected_extension == "docx":
            # DOCX is an OpenXML ZIP container, must start with PK signature
            if not file_bytes.startswith((b"PK\x03\x04", b"PK\x05\x06", b"PK\x07\x08")):
                raise MalformedFileError(
                    "File has .docx extension but lacks standard PK ZIP magic header."
                )
            return "docx"

        if expected_extension == "doc":
            # Legacy Word (OLE2 Compound Binary) or DOCX named .doc
            if file_bytes.startswith(b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"):
                return "doc"
            if file_bytes.startswith(b"PK\x03\x04"):
                return "docx"
            raise MalformedFileError(
                "File has .doc extension but lacks OLE2 Compound Document magic header."
            )

        if expected_extension == "txt":
            # Text files must not have executable or binary headers
            if file_bytes.startswith((b"\x00", b"\xff\xfe", b"\xfe\xff")):
                if file_bytes.startswith(b"\x00"):
                    raise MalformedFileError("Text file starts with binary null byte.")
            return "txt"

        return expected_extension

    @staticmethod
    def validate_mime_type(
        file_bytes: bytes,
        filename: str,
        allowed_mime_types: Optional[Set[str]] = None,
    ) -> str:
        """Inspect and validate MIME type compatibility."""
        guessed_type, _ = mimetypes.guess_type(filename)
        detected_mime = guessed_type or "application/octet-stream"

        allowed = allowed_mime_types or DEFAULT_ALLOWED_MIME_TYPES
        if detected_mime not in allowed and detected_mime != "application/octet-stream":
            raise FileFormatError(
                f"Unsupported MIME type '{detected_mime}' for file '{filename}'."
            )

        return detected_mime

    @staticmethod
    def validate_file_integrity(file_bytes: bytes, file_type: str) -> None:
        """Perform structural integrity parsing checks for PDF, DOCX, DOC, and TXT formats."""
        if file_type == "pdf":
            # PDF structural check: Must have %%EOF marker in file
            if b"%%EOF" not in file_bytes:
                raise MalformedFileError(
                    "Malformed PDF: Missing end-of-file marker ('%%EOF'). File may be truncated."
                )
            # Minimum viable PDF size check
            if len(file_bytes) < 32:
                raise MalformedFileError("Malformed PDF: Document length is below minimal PDF syntax limit.")

        elif file_type == "docx":
            # ZIP structure and OpenXML integrity verification
            try:
                with zipfile.ZipFile(io.BytesIO(file_bytes)) as zf:
                    # Test for zip corruption
                    bad_file = zf.testzip()
                    if bad_file:
                        raise MalformedFileError(f"Malformed DOCX: Corrupted archive member '{bad_file}'.")

                    entries = zf.infolist()
                    if not entries:
                        raise MalformedFileError("Malformed DOCX: ZIP container is completely empty.")

                    # Zip slip traversal check
                    for entry in entries:
                        norm = entry.filename.replace("\\", "/")
                        if norm.startswith("/") or ".." in norm.split("/"):
                            raise DangerousContentError(
                                f"Archive traversal attempt in DOCX entry: '{entry.filename}'."
                            )

                    # Zip bomb protection (decompression ratio and absolute limits)
                    total_uncompressed = sum(e.file_size for e in entries)
                    compressed_size = max(1, len(file_bytes))
                    max_allowed_uncompressed = 100 * 1024 * 1024  # 100 MB max uncompressed

                    if total_uncompressed > max_allowed_uncompressed:
                        raise DangerousContentError(
                            f"DOCX uncompressed payload ({total_uncompressed / (1024*1024):.1f} MB) exceeds safety threshold."
                        )

                    if compressed_size > 1024 and (total_uncompressed / compressed_size) > 100.0:
                        raise DangerousContentError(
                            "DOCX compression ratio exceeds 100:1 (potential decompression bomb)."
                        )

                    # DOCX specification requires [Content_Types].xml and word/ directory
                    filenames = {e.filename for e in entries}
                    has_content_types = "[Content_Types].xml" in filenames
                    has_word_content = any(name.startswith("word/") for name in filenames)

                    if not (has_content_types and has_word_content):
                        raise MalformedFileError(
                            "Malformed DOCX: Missing required OpenXML structures ('[Content_Types].xml' or 'word/')."
                        )

            except zipfile.BadZipFile as exc:
                raise MalformedFileError(f"Malformed DOCX: Not a valid ZIP archive ({exc}).") from exc

        elif file_type == "doc":
            if len(file_bytes) < 512:
                raise MalformedFileError("Malformed DOC: Legacy compound document is smaller than 512-byte header.")

        elif file_type == "txt":
            # Check text decodability and null-byte / non-printable corruption
            decoded = None
            for encoding in ("utf-8", "latin-1", "utf-16"):
                try:
                    decoded = file_bytes.decode(encoding)
                    break
                except UnicodeDecodeError:
                    continue

            if decoded is None:
                raise MalformedFileError("Malformed TXT: Content could not be decoded as text.")

            if b"\x00" in file_bytes:
                raise MalformedFileError("Malformed TXT: Text file contains binary null bytes (0x00).")

            # Binary character density check: Non-whitespace control chars
            sample = file_bytes[:4096]
            control_chars = sum(1 for byte in sample if byte < 32 and byte not in (9, 10, 13))
            if len(sample) > 0 and (control_chars / len(sample)) > 0.10:
                raise MalformedFileError("Malformed TXT: High density of non-printable binary control characters.")

    @staticmethod
    def check_dangerous_content(file_bytes: bytes, file_type: str) -> List[str]:
        """Inspect file content for exploits, embedded macros, XXE, and active scripting."""
        findings: List[str] = []

        if file_type == "pdf":
            # Search for dangerous PDF action dictionaries & embedded execution
            for pattern, description in PDF_DANGEROUS_PATTERNS:
                if pattern.search(file_bytes):
                    findings.append(description)

            if findings:
                raise DangerousContentError(
                    f"Malicious content detected in PDF: {'; '.join(findings)}."
                )

        elif file_type == "docx":
            try:
                with zipfile.ZipFile(io.BytesIO(file_bytes)) as zf:
                    for entry in zf.infolist():
                        fname = entry.filename.lower()

                        # 1. Macro and executable payload detection
                        if fname.endswith((".bin", ".vbs", ".exe", ".bat", ".cmd", ".ps1", ".dll", ".scr")):
                            findings.append(f"Executable or macro binary entry detected: '{entry.filename}'")
                        if "vbaproject" in fname or "vbalegacy" in fname:
                            findings.append(f"VBA macro project detected: '{entry.filename}'")

                        # 2. Embedded objects
                        if fname.startswith("word/embeddings/"):
                            findings.append(f"Embedded OLE package detected: '{entry.filename}'")

                        # 3. XML External Entity (XXE) inspection on XML components
                        if fname.endswith(".xml") or fname.endswith(".rels"):
                            xml_bytes = zf.read(entry)
                            if b"<!DOCTYPE" in xml_bytes:
                                if b"ENTITY" in xml_bytes or b"SYSTEM" in xml_bytes or b"PUBLIC" in xml_bytes:
                                    findings.append(f"Potential XXE injection in XML entry '{entry.filename}'")

                            # 4. External template / protocol injection in relationship files
                            if fname.endswith(".rels"):
                                for dangerous_proto in (b'target="file:', b'target="ms-msdt:', b'target="javascript:'):
                                    if dangerous_proto in xml_bytes.lower():
                                        findings.append(f"Dangerous external target protocol in '{entry.filename}'")

            except zipfile.BadZipFile:
                pass  # Malformed zip is caught in integrity checks

            if findings:
                raise DangerousContentError(
                    f"Security violation in DOCX file: {'; '.join(findings)}."
                )

        elif file_type == "txt":
            try:
                text_content = file_bytes.decode("utf-8", errors="replace")
                for pattern, description in TXT_DANGEROUS_PATTERNS:
                    if pattern.search(text_content):
                        findings.append(description)
            except Exception:
                pass

            if findings:
                raise DangerousContentError(
                    f"Security violation in TXT file: {'; '.join(findings)}."
                )

        return findings

    @staticmethod
    def validate(
        file_bytes: bytes,
        filename: str,
        max_size_bytes: Optional[int] = None,
        allowed_extensions: Optional[Set[str]] = None,
        allowed_mime_types: Optional[Set[str]] = None,
        check_dangerous_content: bool = True,
    ) -> Dict[str, Any]:
        """Execute comprehensive multi-stage security validation.

        Args:
            file_bytes: Raw bytes of the uploaded file.
            filename: Original or claimed filename.
            max_size_bytes: Optional custom maximum size in bytes.
            allowed_extensions: Optional custom extension whitelist.
            allowed_mime_types: Optional custom MIME whitelist.
            check_dangerous_content: Whether to run payload and exploit inspection.

        Returns:
            Dict containing validation metadata (sanitized filename, detected format, size, etc.)

        Raises:
            FileSizeError: If file is empty or exceeds size limits.
            FileFormatError: If file extension or MIME type is unsupported.
            MalformedFileError: If file structure or magic bytes are invalid.
            DangerousContentError: If executable signatures, macros, or exploits are detected.
            FileSecurityError: For path traversal or other general security failures.
        """
        # 1. Extension check
        extension = FileSecurityValidator.validate_extension(
            filename=filename,
            allowed_extensions=allowed_extensions,
        )

        # 2. MIME/type check
        mime_type = FileSecurityValidator.validate_mime_type(
            file_bytes=file_bytes,
            filename=filename,
            allowed_mime_types=allowed_mime_types,
        )

        # 3. Size check (enforces non-empty and upper limit)
        size = FileSecurityValidator.validate_size(
            file_bytes=file_bytes,
            max_size_bytes=max_size_bytes,
        )

        # 4. Magic-byte check
        detected_type = FileSecurityValidator.validate_magic_bytes(
            file_bytes=file_bytes,
            expected_extension=extension,
        )

        # 5. Malformed file checks
        FileSecurityValidator.validate_file_integrity(
            file_bytes=file_bytes,
            file_type=detected_type,
        )

        # 6. Potentially dangerous content checks
        if check_dangerous_content:
            FileSecurityValidator.check_dangerous_content(
                file_bytes=file_bytes,
                file_type=detected_type,
            )

        clean_filename = os.path.basename(filename.replace("\\", "/"))
        logger.info(
            "file_security_validation_passed",
            filename=clean_filename,
            file_type=detected_type,
            size_bytes=size,
            mime_type=mime_type,
        )

        return {
            "status": "valid",
            "filename": clean_filename,
            "file_type": detected_type,
            "mime_type": mime_type,
            "size_bytes": size,
        }
