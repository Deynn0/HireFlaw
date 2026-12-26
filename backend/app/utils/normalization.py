"""String normalisation helpers."""
import re
import unicodedata


def normalize_string(s: str) -> str:
    s = unicodedata.normalize('NFKD', s)
    s = s.encode('ascii', 'ignore').decode('ascii')
    return re.sub(r'\s+', ' ', s).strip().lower()

def normalize_skill_name(name: str) -> str:
    return re.sub(r'[^a-z0-9+#. ]', '', normalize_string(name))