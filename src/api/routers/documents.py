import tempfile
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException

from src.api.schemas import UploadResponse
from src.model.document_loader import load_pdf_from_bytes
from src.model.splitter import split_documents
from src.model.elastic_store import clear_elastic_index, save_chunks_to_elastic
from src.model.pgvector_store import clear_pgvector_table, save_chunks_to_pgvector
from src.model.embeddings import create_embedding_model
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/documents", tags=["documents"])

embedding_model = create_embedding_model()

@router.post("/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...)):

    logger.info(f"Chiamata api /upload")

    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Solo file PDF accettati.")

    content = await file.read()
    pages = await load_pdf_from_bytes(content)
    chunks = split_documents(pages)

    clear_elastic_index()
    clear_pgvector_table()
    save_chunks_to_elastic(chunks)
    save_chunks_to_pgvector(chunks, embedding_model)

    return UploadResponse(filename=file.filename, chunks_indexed=len(chunks))