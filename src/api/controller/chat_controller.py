import logging
import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies import get_chat_service, get_current_user, get_db_session, get_notebook_service
from src.api.schemas import ChatMessageResponse, ChatSessionResponse, ChatSessionUpdateRequest
from src.service.chat_service import ChatService, ChatSessionNotFoundError
from src.service.notebook_service import NotebookNotFoundError, NotebookService

logger = logging.getLogger(__name__)
router = APIRouter(tags=["chat"])


@router.post("/notebooks/{notebook_id}/sessions", response_model=ChatSessionResponse)
async def create_chat_session(
    notebook_id: uuid.UUID,
    notebook_service: NotebookService = Depends(get_notebook_service),
    chat_service: ChatService = Depends(get_chat_service),
    db: AsyncSession = Depends(get_db_session),
    user: dict = Depends(get_current_user),
):
    try:
        await notebook_service.get(db, notebook_id, user["sub"])
    except NotebookNotFoundError:
        raise HTTPException(status_code=404, detail="Notebook non trovato")

    return await chat_service.create_session(db, notebook_id, user["sub"], title=None)


@router.get("/notebooks/{notebook_id}/sessions", response_model=list[ChatSessionResponse])
async def list_chat_sessions(
    notebook_id: uuid.UUID,
    notebook_service: NotebookService = Depends(get_notebook_service),
    chat_service: ChatService = Depends(get_chat_service),
    db: AsyncSession = Depends(get_db_session),
    user: dict = Depends(get_current_user),
):
    try:
        await notebook_service.get(db, notebook_id, user["sub"])
    except NotebookNotFoundError:
        raise HTTPException(status_code=404, detail="Notebook non trovato")

    return await chat_service.list_sessions(db, notebook_id, user["sub"])


@router.get("/chat/sessions/{session_id}/messages", response_model=list[ChatMessageResponse])
async def list_chat_messages(
    session_id: uuid.UUID,
    chat_service: ChatService = Depends(get_chat_service),
    db: AsyncSession = Depends(get_db_session),
    user: dict = Depends(get_current_user),
):
    try:
        return await chat_service.list_messages(db, session_id, user["sub"])
    except ChatSessionNotFoundError:
        raise HTTPException(status_code=404, detail="Sessione di chat non trovata")


@router.patch("/chat/sessions/{session_id}", response_model=ChatSessionResponse)
async def rename_chat_session(
    session_id: uuid.UUID,
    request: ChatSessionUpdateRequest,
    chat_service: ChatService = Depends(get_chat_service),
    db: AsyncSession = Depends(get_db_session),
    user: dict = Depends(get_current_user),
):
    try:
        return await chat_service.rename_session(db, session_id, user["sub"], request.title)
    except ChatSessionNotFoundError:
        raise HTTPException(status_code=404, detail="Sessione di chat non trovata")


@router.delete("/chat/sessions/{session_id}", status_code=204)
async def delete_chat_session(
    session_id: uuid.UUID,
    chat_service: ChatService = Depends(get_chat_service),
    db: AsyncSession = Depends(get_db_session),
    user: dict = Depends(get_current_user),
):
    try:
        await chat_service.delete_session(db, session_id, user["sub"])
    except ChatSessionNotFoundError:
        raise HTTPException(status_code=404, detail="Sessione di chat non trovata")
