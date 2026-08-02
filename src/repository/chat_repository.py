import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.models import ChatMessage, ChatSession


async def create_session(
    db: AsyncSession, notebook_id: uuid.UUID, user_id: str, title: str | None
) -> ChatSession:
    chat_session = ChatSession(notebook_id=notebook_id, user_id=user_id, title=title)
    db.add(chat_session)
    await db.commit()
    await db.refresh(chat_session)
    return chat_session


async def list_sessions(db: AsyncSession, notebook_id: uuid.UUID, user_id: str) -> list[ChatSession]:
    result = await db.execute(
        select(ChatSession)
        .where(ChatSession.notebook_id == notebook_id, ChatSession.user_id == user_id)
        .order_by(ChatSession.created_at.desc())
    )
    return list(result.scalars().all())


async def get_session(db: AsyncSession, session_id: uuid.UUID, user_id: str) -> ChatSession | None:
    result = await db.execute(
        select(ChatSession).where(ChatSession.id == session_id, ChatSession.user_id == user_id)
    )
    return result.scalar_one_or_none()


async def update_title(db: AsyncSession, chat_session: ChatSession, title: str) -> ChatSession:
    chat_session.title = title
    await db.commit()
    await db.refresh(chat_session)
    return chat_session


async def delete(db: AsyncSession, chat_session: ChatSession) -> None:
    await db.delete(chat_session)
    await db.commit()


async def add_message(
    db: AsyncSession, session_id: uuid.UUID, role: str, content: str, sources: list | None
) -> ChatMessage:
    message = ChatMessage(session_id=session_id, role=role, content=content, sources=sources)
    db.add(message)
    await db.commit()
    await db.refresh(message)
    return message


async def list_messages(db: AsyncSession, session_id: uuid.UUID) -> list[ChatMessage]:
    result = await db.execute(
        select(ChatMessage).where(ChatMessage.session_id == session_id).order_by(ChatMessage.created_at)
    )
    return list(result.scalars().all())
