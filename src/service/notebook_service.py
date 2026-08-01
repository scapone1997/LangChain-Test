import logging
import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from src.db.models import Notebook
from src.repository import notebook_repository

logger = logging.getLogger(__name__)


class NotebookNotFoundError(Exception):
    pass


class NotebookService:

    async def create(
        self, db: AsyncSession, user_id: str, name: str, description: str | None
    ) -> Notebook:
        notebook = await notebook_repository.create(db, user_id, name, description)
        logger.info(f"Notebook creato: id={notebook.id}, user_id={user_id}, name={name!r}")
        return notebook

    async def list_for_user(self, db: AsyncSession, user_id: str) -> list[Notebook]:
        return await notebook_repository.list_for_user(db, user_id)

    async def get(self, db: AsyncSession, notebook_id: uuid.UUID, user_id: str) -> Notebook:
        notebook = await notebook_repository.get(db, notebook_id, user_id)
        if notebook is None:
            logger.warning(f"Notebook non trovato o non autorizzato: id={notebook_id}, user_id={user_id}")
            raise NotebookNotFoundError(notebook_id)
        return notebook

    async def delete(self, db: AsyncSession, notebook_id: uuid.UUID, user_id: str) -> None:
        notebook = await self.get(db, notebook_id, user_id)
        await notebook_repository.delete(db, notebook)
        logger.info(f"Notebook eliminato: id={notebook_id}, user_id={user_id}")
