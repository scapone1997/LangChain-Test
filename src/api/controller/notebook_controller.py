import logging
import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies import get_current_user, get_db_session, get_document_service, get_notebook_service
from src.api.schemas import DocumentResponse, NotebookCreate, NotebookResponse
from src.service.document_service import DocumentService
from src.service.notebook_service import NotebookNotFoundError, NotebookService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/notebooks", tags=["notebooks"])


@router.post("", response_model=NotebookResponse)
async def create_notebook(
    request: NotebookCreate,
    notebook_service: NotebookService = Depends(get_notebook_service),
    db: AsyncSession = Depends(get_db_session),
    user: dict = Depends(get_current_user),
):
    notebook = await notebook_service.create(db, user["sub"], request.name, request.description)
    return notebook


@router.get("", response_model=list[NotebookResponse])
async def list_notebooks(
    notebook_service: NotebookService = Depends(get_notebook_service),
    db: AsyncSession = Depends(get_db_session),
    user: dict = Depends(get_current_user),
):
    return await notebook_service.list_for_user(db, user["sub"])


@router.get("/{notebook_id}", response_model=NotebookResponse)
async def get_notebook(
    notebook_id: uuid.UUID,
    notebook_service: NotebookService = Depends(get_notebook_service),
    db: AsyncSession = Depends(get_db_session),
    user: dict = Depends(get_current_user),
):
    try:
        return await notebook_service.get(db, notebook_id, user["sub"])
    except NotebookNotFoundError:
        raise HTTPException(status_code=404, detail="Notebook non trovato")


@router.get("/{notebook_id}/documents", response_model=list[DocumentResponse])
async def list_documents(
    notebook_id: uuid.UUID,
    notebook_service: NotebookService = Depends(get_notebook_service),
    document_service: DocumentService = Depends(get_document_service),
    db: AsyncSession = Depends(get_db_session),
    user: dict = Depends(get_current_user),
):
    try:
        await notebook_service.get(db, notebook_id, user["sub"])
    except NotebookNotFoundError:
        raise HTTPException(status_code=404, detail="Notebook non trovato")

    return await document_service.list_documents(db, notebook_id)


@router.delete("/{notebook_id}", status_code=204)
async def delete_notebook(
    notebook_id: uuid.UUID,
    notebook_service: NotebookService = Depends(get_notebook_service),
    document_service: DocumentService = Depends(get_document_service),
    db: AsyncSession = Depends(get_db_session),
    user: dict = Depends(get_current_user),
):
    try:
        await notebook_service.delete(db, notebook_id, user["sub"])
    except NotebookNotFoundError:
        raise HTTPException(status_code=404, detail="Notebook non trovato")

    await document_service.delete_notebook_chunks(notebook_id)
    logger.info(f"Notebook {notebook_id} cancellato da user_id={user['sub']}")
