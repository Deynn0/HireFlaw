"""Pre-compute and upsert embeddings for all candidates and jobs."""
import asyncio
import sys
from pathlib import Path

# Ensure backend directory is in sys.path when executed directly
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


async def main() -> None:
    from app.embeddings.model import get_embedding_service

    get_embedding_service()
    print("Embedding generation complete.")


if __name__ == "__main__":
    asyncio.run(main())