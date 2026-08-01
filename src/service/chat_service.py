import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from src.db.models import ChatMessage, ChatSession
from src.repository import chat_repository


class ChatSessionNotFoundError(Exception):
    pass


class ChatService:

    async def create_session(
        self, db: AsyncSession, notebook_id: uuid.UUID, user_id: str, title: str | None
    ) -> ChatSession:
        return await chat_repository.create_session(db, notebook_id, user_id, title)

    async def list_sessions(
        self, db: AsyncSession, notebook_id: uuid.UUID, user_id: str
    ) -> list[ChatSession]:
        return await chat_repository.list_sessions(db, notebook_id, user_id)

    async def get_session(self, db: AsyncSession, session_id: uuid.UUID, user_id: str) -> ChatSession:
        chat_session = await chat_repository.get_session(db, session_id, user_id)
        if chat_session is None:
            raise ChatSessionNotFoundError(session_id)
        return chat_session

    async def get_session_in_notebook(
        self, db: AsyncSession, session_id: uuid.UUID, notebook_id: uuid.UUID, user_id: str
    ) -> ChatSession:
        chat_session = await self.get_session(db, session_id, user_id)
        if chat_session.notebook_id != notebook_id:
            raise ChatSessionNotFoundError(session_id)
        return chat_session

    async def list_messages(
        self, db: AsyncSession, session_id: uuid.UUID, user_id: str
    ) -> list[ChatMessage]:
        await self.get_session(db, session_id, user_id)
        return await chat_repository.list_messages(db, session_id)

    async def add_message(
        self, db: AsyncSession, session_id: uuid.UUID, role: str, content: str, sources: list | None
    ) -> ChatMessage:
        return await chat_repository.add_message(db, session_id, role, content, sources)
