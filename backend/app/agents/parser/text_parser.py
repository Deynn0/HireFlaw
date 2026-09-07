"""Plain-text resume normalisation."""

import asyncio
import re


class TextParser:
    @staticmethod
    async def extract(file_path: str) -> str:
        return await asyncio.to_thread(TextParser._sync_extract, file_path)

    @staticmethod
    def _sync_extract(file_path: str) -> str:
        with open(file_path, encoding="utf-8", errors="replace") as f:
            text = f.read()
        # Normalise whitespace
        text = re.sub(r"\r\n", "\n", text)
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()
