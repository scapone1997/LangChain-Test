import logging
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from src.api.schemas import UploadResponse
from src.service.document_service import DocumentService
from src.api.dependencies import get_document_service, get_current_user

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/upload", response_model=UploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    document_service: DocumentService = Depends(get_document_service),
    user: dict = Depends(get_current_user)
):
    logger.info(f"Upload ricevuto: {file.filename} da user_id={user['sub']}")

    if not file.filename.endswith(".pdf"):
        logger.warning(f"File rifiutato: {file.filename}")
        raise HTTPException(status_code=400, detail="Solo file PDF accettati.")

    content = await file.read()
    chunks_indexed = await document_service.index_document(content, file.filename, user["sub"])

    return UploadResponse(filename=file.filename, chunks_indexed=chunks_indexed)