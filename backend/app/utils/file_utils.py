"""File system utilities."""
import os, shutil, uuid
from pathlib import Path
from app.config.settings import settings

def save_upload(content: bytes, original_filename: str) -> str:
    ext = Path(original_filename).suffix.lower()
    dest_dir = Path(settings.UPLOAD_DIR) / ext.lstrip('.')
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / f'{uuid.uuid4()}{ext}'
    dest.write_bytes(content)
    return str(dest)

def delete_file(file_path: str) -> None:
    try:
        os.remove(file_path)
    except FileNotFoundError:
        pass