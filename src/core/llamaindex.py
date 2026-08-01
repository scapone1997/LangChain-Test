import logging

from llama_index.core import VectorStoreIndex, StorageContext
from llama_index.core.settings import Settings
from llama_index.vector_stores.postgres import PGVectorStore
from llama_index.embeddings.ollama import OllamaEmbedding
from llama_index.llms.ollama import Ollama
from src.config import settings as app_settings
import sqlalchemy

logger = logging.getLogger(__name__)


def create_vector_store() -> PGVectorStore:
    # PGVectorStore usa SQLAlchemy async internamente — richiede il driver asyncpg
    logger.info(
        f"Connessione a PGVectorStore: tabella=llamaindex_chunks, "
        f"embed_dim={app_settings.embedding_dimension}"
    )
    return PGVectorStore(
        connection_string=app_settings.postgres_dsn,
        async_connection_string=app_settings.async_postgres_dsn,
        table_name="llamaindex_chunks",
        embed_dim=app_settings.embedding_dimension,
    )

def create_llamaindex_settings():
    logger.info(
        f"Configurazione LlamaIndex: llm={app_settings.llm_model}, "
        f"context_window={app_settings.llm_context_window}, "
        f"request_timeout={app_settings.llm_request_timeout}, "
        f"embedding={app_settings.embedding_model}, chunk_size={app_settings.chunk_size}, "
        f"chunk_overlap={app_settings.chunk_overlap}"
    )
    Settings.llm = Ollama(
        model=app_settings.llm_model,
        temperature=0,
        # Senza context_window esplicito, llama-index interroga Ollama per il
        # contesto nativo del modello (per qwen3:30b è enorme) e Ollama prova
        # ad allocare la KV cache di conseguenza, causando OOM. Il valore va
        # in "num_ctx": non aggiungerlo di nuovo via additional_kwargs.
        context_window=app_settings.llm_context_window,
        request_timeout=app_settings.llm_request_timeout,
    )
    Settings.embed_model = OllamaEmbedding(
        model_name=app_settings.embedding_model
    )
    Settings.chunk_size = app_settings.chunk_size
    Settings.chunk_overlap = app_settings.chunk_overlap