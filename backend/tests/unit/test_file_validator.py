"""Unit tests for FileSecurityValidator across all 6 validation layers."""

import io
import sys
import unittest
import zipfile

from app.security.file_validator import (
    DangerousContentError,
    FileFormatError,
    FileSecurityError,
    FileSecurityValidator,
    FileSizeError,
    MalformedFileError,
)


def create_valid_pdf_bytes(content: str = "Candidate Resume Text") -> bytes:
    """Generate minimal valid PDF byte sequence."""
    pdf = (
        b"%PDF-1.4\n"
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n"
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /Contents 4 0 R >>\nendobj\n"
        b"4 0 obj\n<< /Length 44 >>\nstream\nBT\n/F1 12 Tf\n( " + content.encode("utf-8") + b" ) Tj\nET\nendstream\nendobj\n"
        b"xref\n0 5\n0000000000 65535 f \n"
        b"trailer\n<< /Size 5 /Root 1 0 R >>\n"
        b"startxref\n300\n%%EOF\n"
    )
    return pdf


def create_valid_docx_bytes(text: str = "Candidate Experience") -> bytes:
    """Generate minimal valid DOCX OpenXML archive."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8"?><Types></Types>')
        zf.writestr(
            "word/document.xml",
            f'<?xml version="1.0" encoding="UTF-8"?><w:document><w:body><w:p><w:t>{text}</w:t></w:p></w:body></w:document>',
        )
    return buf.getvalue()


class TestFileSecurityValidator(unittest.TestCase):
    """Test suite exercising all six validation checks."""

    # 1. Valid File Tests
    def test_validate_valid_pdf(self):
        pdf_bytes = create_valid_pdf_bytes("John Doe - Software Engineer")
        result = FileSecurityValidator.validate(pdf_bytes, "john_doe_resume.pdf")
        self.assertEqual(result["status"], "valid")
        self.assertEqual(result["file_type"], "pdf")
        self.assertEqual(result["size_bytes"], len(pdf_bytes))

    def test_validate_valid_docx(self):
        docx_bytes = create_valid_docx_bytes("Jane Smith - Product Manager")
        result = FileSecurityValidator.validate(docx_bytes, "jane_smith.docx")
        self.assertEqual(result["status"], "valid")
        self.assertEqual(result["file_type"], "docx")
        self.assertEqual(result["size_bytes"], len(docx_bytes))

    def test_validate_valid_txt(self):
        txt_bytes = "Full Name: Alice Bob\nExperience: 5 years in Python and AI engineering.".encode("utf-8")
        result = FileSecurityValidator.validate(txt_bytes, "alice_resume.txt")
        self.assertEqual(result["status"], "valid")
        self.assertEqual(result["file_type"], "txt")

    def test_valid_pdf_with_javascript_developer_body_text(self):
        """Ensure legitimate resumes mentioning 'JavaScript' as body text are NOT falsely rejected."""
        pdf_bytes = create_valid_pdf_bytes("Senior JavaScript Developer with 8 years of React/Node experience")
        result = FileSecurityValidator.validate(pdf_bytes, "resume.pdf")
        self.assertEqual(result["status"], "valid")

    # 2. Extension & Path Traversal Tests
    def test_reject_missing_or_empty_filename(self):
        with self.assertRaises(FileFormatError):
            FileSecurityValidator.validate(b"dummy", "")

    def test_reject_null_byte_in_filename(self):
        with self.assertRaises(FileSecurityError):
            FileSecurityValidator.validate(b"dummy", "resume.pdf\x00.exe")

    def test_reject_directory_traversal(self):
        with self.assertRaises(FileSecurityError):
            FileSecurityValidator.validate(b"dummy", "../../etc/passwd.pdf")

    def test_reject_disallowed_extension(self):
        with self.assertRaises(FileFormatError):
            FileSecurityValidator.validate(b"dummy", "resume.png")

    def test_reject_double_extension_with_executable(self):
        with self.assertRaises(DangerousContentError):
            FileSecurityValidator.validate(b"dummy", "resume.pdf.exe")

    def test_reject_executable_extension(self):
        with self.assertRaises(DangerousContentError):
            FileSecurityValidator.validate(b"dummy", "malware.exe")

    # 3. Size Check Tests
    def test_reject_zero_byte_empty_file(self):
        with self.assertRaises(FileSizeError):
            FileSecurityValidator.validate(b"", "empty_resume.pdf")

    def test_reject_oversized_file(self):
        oversized = b"a" * (11 * 1024 * 1024)
        with self.assertRaises(FileSizeError):
            FileSecurityValidator.validate(oversized, "huge_resume.txt")

    # 4. Magic-Byte Check Tests
    def test_reject_executable_pe_magic_bytes(self):
        fake_pdf = b"MZ\x90\x00" + b"\x00" * 200
        with self.assertRaises(DangerousContentError):
            FileSecurityValidator.validate(fake_pdf, "fake.pdf")

    def test_reject_elf_magic_bytes(self):
        fake_docx = b"\x7fELF" + b"\x00" * 200
        with self.assertRaises(DangerousContentError):
            FileSecurityValidator.validate(fake_docx, "fake.docx")

    def test_reject_extension_magic_mismatch_pdf(self):
        invalid_pdf = b"This is just plain text masquerading as a PDF file."
        with self.assertRaises(MalformedFileError):
            FileSecurityValidator.validate(invalid_pdf, "test.pdf")

    def test_reject_extension_magic_mismatch_docx(self):
        invalid_docx = b"%PDF-1.4 valid pdf disguised as docx"
        with self.assertRaises(MalformedFileError):
            FileSecurityValidator.validate(invalid_docx, "test.docx")

    # 5. Malformed File Checks
    def test_reject_truncated_pdf_missing_eof(self):
        truncated_pdf = b"%PDF-1.4\n1 0 obj<<>>endobj\n"
        with self.assertRaises(MalformedFileError):
            FileSecurityValidator.validate(truncated_pdf, "truncated.pdf")

    def test_reject_corrupted_docx_zip(self):
        corrupted_docx = b"PK\x03\x04corrupted_zip_bytes_here"
        with self.assertRaises(MalformedFileError):
            FileSecurityValidator.validate(corrupted_docx, "corrupted.docx")

    def test_reject_docx_missing_openxml_structure(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as zf:
            zf.writestr("some_other_file.txt", "hello")
        non_docx_zip = buf.getvalue()

        with self.assertRaises(MalformedFileError):
            FileSecurityValidator.validate(non_docx_zip, "fake.docx")

    def test_reject_docx_archive_path_traversal(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as zf:
            zf.writestr("../../../etc/shadow", "root:x:0:0")
            zf.writestr("[Content_Types].xml", "<Types></Types>")
            zf.writestr("word/document.xml", "<w:document></w:document>")
        traversal_zip = buf.getvalue()

        with self.assertRaises(DangerousContentError):
            FileSecurityValidator.validate(traversal_zip, "traversal.docx")

    def test_reject_txt_with_binary_null_bytes(self):
        binary_txt = b"Hello\x00\x00\x00\x01\x02World"
        with self.assertRaises(MalformedFileError):
            FileSecurityValidator.validate(binary_txt, "binary.txt")

    # 6. Potentially Dangerous Content Checks
    def test_reject_pdf_with_embedded_javascript(self):
        malicious_pdf = (
            b"%PDF-1.4\n"
            b"1 0 obj\n<< /Type /Action /S /JavaScript /JS (app.alert('PWNED');) >>\nendobj\n"
            b"trailer\n<< /Root 1 0 R >>\n"
            b"startxref\n100\n%%EOF\n"
        )
        with self.assertRaises(DangerousContentError):
            FileSecurityValidator.validate(malicious_pdf, "exploit.pdf")

    def test_reject_pdf_with_launch_action(self):
        malicious_pdf = (
            b"%PDF-1.4\n"
            b"1 0 obj\n<< /Type /Action /S /Launch /F (cmd.exe) >>\nendobj\n"
            b"trailer\n<< /Root 1 0 R >>\n"
            b"startxref\n100\n%%EOF\n"
        )
        with self.assertRaises(DangerousContentError):
            FileSecurityValidator.validate(malicious_pdf, "launch.pdf")

    def test_reject_pdf_with_embedded_files(self):
        malicious_pdf = (
            b"%PDF-1.4\n"
            b"1 0 obj\n<< /Type /Names /EmbeddedFiles << /Names [ (payload.exe) 2 0 R ] >> >>\nendobj\n"
            b"trailer\n<< /Root 1 0 R >>\n"
            b"startxref\n100\n%%EOF\n"
        )
        with self.assertRaises(DangerousContentError):
            FileSecurityValidator.validate(malicious_pdf, "embedded.pdf")

    def test_reject_docx_with_vba_macro(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as zf:
            zf.writestr("[Content_Types].xml", "<Types></Types>")
            zf.writestr("word/document.xml", "<w:document></w:document>")
            zf.writestr("word/vbaProject.bin", b"VBA_MACRO_PAYLOAD_HERE")
        macro_docx = buf.getvalue()

        with self.assertRaises(DangerousContentError):
            FileSecurityValidator.validate(macro_docx, "macro.docx")

    def test_reject_docx_with_embedded_executable(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as zf:
            zf.writestr("[Content_Types].xml", "<Types></Types>")
            zf.writestr("word/document.xml", "<w:document></w:document>")
            zf.writestr("word/embeddings/payload.exe", b"MZ\x90\x00")
        embedded_exe_docx = buf.getvalue()

        with self.assertRaises(DangerousContentError):
            FileSecurityValidator.validate(embedded_exe_docx, "trojan.docx")

    def test_reject_docx_with_xxe(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as zf:
            zf.writestr("[Content_Types].xml", "<Types></Types>")
            zf.writestr(
                "word/document.xml",
                '<?xml version="1.0"?><!DOCTYPE doc [<!ENTITY xxe SYSTEM "file:///etc/passwd">]><w:document>&xxe;</w:document>',
            )
        xxe_docx = buf.getvalue()

        with self.assertRaises(DangerousContentError):
            FileSecurityValidator.validate(xxe_docx, "xxe.docx")

    def test_reject_txt_with_script_tag(self):
        malicious_txt = "Candidate Name: Evil<script>alert('xss')</script>".encode("utf-8")
        with self.assertRaises(DangerousContentError):
            FileSecurityValidator.validate(malicious_txt, "xss.txt")


if __name__ == "__main__":
    unittest.main()
