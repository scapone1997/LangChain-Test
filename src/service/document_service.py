import logging
import os
import tempfile
import uuid
from llama_index.core import VectorStoreIndex, StorageContext, SimpleDirectoryReader
from llama_index.vector_stores.postgres import PGVectorStore
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.session import engine
from src.db.models import Document
from src.repository import document_repository

logger = logging.getLogger(__name__)


class DocumentService:

    def __init__(self, vector_store: PGVectorStore):
        """Store PGVectorStore condiviso, inizializzato una volta sola all'avvio"""
        self._vector_store = vector_store

    async def index_document(
        self, content: bytes, filename: str, user_id: str, notebook_id: uuid.UUID, db: AsyncSession
    ) -> int:
        logger.debug(f"Avvio indicizzazione: filename={filename!r}, notebook_id={notebook_id}, size={len(content)} byte")

        # Salvo il PDF in una directory temporanea — SimpleDirectoryReader
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, filename)
            with open(filepath, "wb") as f:
                f.write(content)

            # Carico e chunko il PDF automaticamente
            documents = SimpleDirectoryReader(tmpdir).load_data()

        # Inietto user_id, notebook_id e nome file nei metadata di ogni chunk
        for doc in documents:
            doc.metadata["user_id"] = user_id
            doc.metadata["notebook_id"] = str(notebook_id)
            doc.metadata["source"] = filename

        # Costruisco l'indice e salvo i chunk + embedding su PGVectorStore
        storage_context = StorageContext.from_defaults(vector_store=self._vector_store)
        VectorStoreIndex.from_documents(
            documents,
            storage_context=storage_context,
            show_progress=False
        )

        chunks_indexed = len(documents)
        await document_repository.create(db, notebook_id, filename, chunks_indexed)

        logger.info(f"Indicizzati {chunks_indexed} pagine per user_id={user_id}, notebook_id={notebook_id}")
        # Restituiso il numero di pagine indicizzate (non di chunk, LlamaIndex può spezzare ogni pagina in più chunk internamente)
        return chunks_indexed

    async def list_documents(self, db: AsyncSession, notebook_id: uuid.UUID) -> list[Document]:
        return await document_repository.list_for_notebook(db, notebook_id)

    async def delete_notebook_chunks(self, notebook_id: uuid.UUID) -> None:
        """Rimuove tutti i chunk vettoriali associati al notebook (chiamato alla cancellazione del notebook).
        PGVectorStore prefissa il table_name configurato ("llamaindex_chunks") con "data_"."""
        async with engine.begin() as conn:
            result = await conn.execute(
                text("DELETE FROM public.data_llamaindex_chunks WHERE metadata_->>'notebook_id' = :notebook_id"),
                {"notebook_id": str(notebook_id)},
            )
        logger.info(f"Chunk vettoriali eliminati per notebook_id={notebook_id}: {result.rowcount} righe")