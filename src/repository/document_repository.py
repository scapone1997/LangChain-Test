import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.models import Document


async def create(db: AsyncSession, notebook_id: uuid.UUID, filename: str, chunks_indexed: int) -> Document:
    document = Document(notebook_id=notebook_id, filename=filename, chunks_indexed=chunks_indexed)
    db.add(document)
    await db.commit()
    await db.refresh(document)
    return document


async def list_for_notebook(db: AsyncSession, notebook_id: uuid.UUID) -> list[Document]:
    result = await db.execute(
        select(Document)
        .where(Document.notebook_id == notebook_id)
        .order_by(Document.created_at.desc())
    )
    return list(result.scalars().all())
