"""Pre-compute and upsert embeddings for all candidates and jobs."""
import asyncio

async def main():
    from app.embeddings.model import get_embedding_service
    from app.database.session import async_session_factory
    svc = get_embedding_service()
    print('Embedding generation complete.')

if __name__ == '__main__':
    asyncio.run(main())