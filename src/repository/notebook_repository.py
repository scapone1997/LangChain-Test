import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.models import Notebook


async def create(db: AsyncSession, user_id: str, name: str, description: str | None) -> Notebook:
    notebook = Notebook(user_id=user_id, name=name, description=description)
    db.add(notebook)
    await db.commit()
    await db.refresh(notebook)
    return notebook


async def list_for_user(db: AsyncSession, user_id: str) -> list[Notebook]:
    result = await db.execute(
        select(Notebook).where(Notebook.user_id == user_id).order_by(Notebook.created_at.desc())
    )
    return list(result.scalars().all())


async def get(db: AsyncSession, notebook_id: uuid.UUID, user_id: str) -> Notebook | None:
    result = await db.execute(
        select(Notebook).where(Notebook.id == notebook_id, Notebook.user_id == user_id)
    )
    return result.scalar_one_or_none()


async def delete(db: AsyncSession, notebook: Notebook) -> None:
    await db.delete(notebook)
    await db.commit()
