"""Text processing utilities."""
import re


def clean_whitespace(text: str) -> str:
    text = re.sub(r'\r\n', '\n', text)
    text = re.sub(r'[ \t]+', ' ', text)
    return re.sub(r'\n{3,}', '\n\n', text).strip()

def truncate(text: str, max_chars: int = 8000) -> str:
    return text[:max_chars] if len(text) > max_chars else text

def extract_emails(text: str) -> list[str]:
    return re.findall(r'[\w.+-]+@[\w-]+\.\w+', text)

def extract_phones(text: str) -> list[str]:
    return re.findall(r'[\+\d][\d\s\-().]{7,15}', text)