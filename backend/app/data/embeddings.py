"""법령 데이터를 임베딩하여 pgvector에 저장."""

import logging

from openai import AsyncOpenAI
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.data.sources.kosha import LawSearchResult

logger = logging.getLogger(__name__)

EMBEDDING_DIM = 1536  # text-embedding-3-large with dimensions=1536 (pgvector 2000 limit)


async def init_vector_table(session: AsyncSession) -> None:
    await session.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
    await session.execute(text(f"""
        CREATE TABLE IF NOT EXISTS law_embeddings (
            id SERIAL PRIMARY KEY,
            doc_id VARCHAR UNIQUE NOT NULL,
            category VARCHAR NOT NULL,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            embedding vector({EMBEDDING_DIM})
        )
    """))
    await session.execute(text("""
        CREATE INDEX IF NOT EXISTS law_embeddings_idx
        ON law_embeddings USING hnsw (embedding vector_cosine_ops)
    """))
    await session.commit()


async def embed_texts(texts: list[str], client: AsyncOpenAI) -> list[list[float]]:
    resp = await client.embeddings.create(
        model=settings.openai_embedding_model,
        input=texts,
        dimensions=EMBEDDING_DIM,
    )
    return [item.embedding for item in resp.data]


async def store_law_embeddings(laws: list[LawSearchResult], session: AsyncSession) -> int:
    client = AsyncOpenAI(api_key=settings.openai_api_key)

    batch_size = 20
    stored = 0

    for i in range(0, len(laws), batch_size):
        batch = laws[i : i + batch_size]
        texts = [f"{law.title}\n{law.content}" for law in batch]

        try:
            embeddings = await embed_texts(texts, client)
        except Exception:
            logger.exception("embedding failed for batch %d", i)
            continue

        for law, emb in zip(batch, embeddings):
            await session.execute(
                text("""
                    INSERT INTO law_embeddings (doc_id, category, title, content, embedding)
                    VALUES (:doc_id, :category, :title, :content, :embedding)
                    ON CONFLICT (doc_id) DO UPDATE SET
                        title = EXCLUDED.title,
                        content = EXCLUDED.content,
                        embedding = EXCLUDED.embedding
                """),
                {
                    "doc_id": law.doc_id,
                    "category": law.category,
                    "title": law.title,
                    "content": law.content,
                    "embedding": str(emb),
                },
            )
            stored += 1

        await session.commit()
        logger.info("stored %d / %d embeddings", stored, len(laws))

    return stored


async def search_similar(query: str, session: AsyncSession, limit: int = 5) -> list[dict]:
    client = AsyncOpenAI(api_key=settings.openai_api_key)
    [query_emb] = await embed_texts([query], client)

    result = await session.execute(
        text("""
            SELECT doc_id, category, title, content,
                   1 - (embedding <=> cast(:query_emb as vector)) as similarity
            FROM law_embeddings
            ORDER BY embedding <=> cast(:query_emb as vector)
            LIMIT :limit
        """),
        {"query_emb": str(query_emb), "limit": limit},
    )

    return [
        {
            "doc_id": row.doc_id,
            "category": row.category,
            "title": row.title,
            "content": row.content,
            "similarity": round(float(row.similarity), 4),
        }
        for row in result
    ]
