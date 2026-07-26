import logging
import os
import tempfile
from llama_index.core import VectorStoreIndex, StorageContext, SimpleDirectoryReader
from llama_index.vector_stores.postgres import PGVectorStore

logger = logging.getLogger(__name__)


class DocumentService:

    def __init__(self, vector_store: PGVectorStore):
        # Store PGVectorStore condiviso, inizializzato una volta sola all'avvio
        self._vector_store = vector_store

    async def index_document(self, content: bytes, filename: str, user_id: str) -> int:
        # Salva il PDF in una directory temporanea — SimpleDirectoryReader
        # richiede un path su disco, non accetta BytesIO in memoria
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, filename)
            with open(filepath, "wb") as f:
                f.write(content)

            # Carica e chunka il PDF automaticamente (chunk_size e chunk_overlap
            # sono configurati globalmente in create_llamaindex_settings())
            documents = SimpleDirectoryReader(tmpdir).load_data()

        # Inietta user_id e nome file nei metadata di ogni chunk,
        # necessari per filtrare i risultati per utente in fase di query
        for doc in documents:
            doc.metadata["user_id"] = user_id
            doc.metadata["source"] = filename

        # Costruisce l'indice e persiste i chunk + embedding su PGVectorStore
        storage_context = StorageContext.from_defaults(vector_store=self._vector_store)
        VectorStoreIndex.from_documents(
            documents,
            storage_context=storage_context,
            show_progress=False
        )

        logger.info(f"Indicizzati {len(documents)} pagine per user_id={user_id}")
        # Restituisce il numero di pagine indicizzate (non di chunk —
        # LlamaIndex può spezzare ogni pagina in più chunk internamente)
        return len(documents)