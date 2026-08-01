import logging
import uuid
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from src.api.schemas import UploadResponse
from src.service.document_service import DocumentService
from src.service.notebook_service import NotebookNotFoundError, NotebookService
from src.api.dependencies import get_document_service, get_db_session, get_notebook_service, get_current_user

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/upload", response_model=UploadResponse)
async def upload_document(
    notebook_id: uuid.UUID = Form(...),
    file: UploadFile = File(...),
    document_service: DocumentService = Depends(get_document_service),
    notebook_service: NotebookService = Depends(get_notebook_service),
    db: AsyncSession = Depends(get_db_session),
    user: dict = Depends(get_current_user)
):
    logger.info(f"Upload ricevuto: {file.filename} da user_id={user['sub']}, notebook_id={notebook_id}")

    try:
        await notebook_service.get(db, notebook_id, user["sub"])
    except NotebookNotFoundError:
        raise HTTPException(status_code=404, detail="Notebook non trovato")

    if not file.filename.endswith(".pdf"):
        logger.warning(f"File rifiutato: {file.filename}")
        raise HTTPException(status_code=400, detail="Solo file PDF accettati.")

    content = await file.read()
    chunks_indexed = await document_service.index_document(content, file.filename, user["sub"], notebook_id, db)

    return UploadResponse(filename=file.filename, chunks_indexed=chunks_indexed, notebook_id=notebook_id)