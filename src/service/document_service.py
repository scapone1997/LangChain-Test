import logging
import os
import tempfile
from llama_index.core import VectorStoreIndex, StorageContext, SimpleDirectoryReader
from llama_index.vector_stores.postgres import PGVectorStore

logger = logging.getLogger(__name__)


class DocumentService:

    def __init__(self, vector_store: PGVectorStore):
        """Store PGVectorStore condiviso, inizializzato una volta sola all'avvio"""
        self._vector_store = vector_store

    async def index_document(self, content: bytes, filename: str, user_id: str) -> int:
        # Salvo il PDF in una directory temporanea — SimpleDirectoryReader
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, filename)
            with open(filepath, "wb") as f:
                f.write(content)

            # Carico e chunko il PDF automaticamente
            documents = SimpleDirectoryReader(tmpdir).load_data()

        # Inietto user_id e nome file nei metadata di ogni chunk
        for doc in documents:
            doc.metadata["user_id"] = user_id
            doc.metadata["source"] = filename

        # Costruisco l'indice e salvo i chunk + embedding su PGVectorStore
        storage_context = StorageContext.from_defaults(vector_store=self._vector_store)
        VectorStoreIndex.from_documents(
            documents,
            storage_context=storage_context,
            show_progress=False
        )

        logger.info(f"Indicizzati {len(documents)} pagine per user_id={user_id}")
        # Restituiso il numero di pagine indicizzate (non di chunk, LlamaIndex può spezzare ogni pagina in più chunk internamente)
        return len(documents)