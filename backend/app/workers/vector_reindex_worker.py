from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


class VectorReindexWorker:

    @staticmethod
    async def rebuild_ivfflat_index(db: AsyncSession):
        await db.execute(
            text(
                """
                REINDEX INDEX ix_embeddings_vector;
                """
            )
        )

        await db.commit()

    @staticmethod
    async def analyze_vector_table(db: AsyncSession):
        await db.execute(
            text(
                """
                ANALYZE embeddings;
                """
            )
        )

        await db.commit()
        