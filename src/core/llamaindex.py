from llama_index.core import VectorStoreIndex, StorageContext
from llama_index.core.settings import Settings
from llama_index.vector_stores.postgres import PGVectorStore
from llama_index.embeddings.ollama import OllamaEmbedding
from llama_index.llms.ollama import Ollama
from src.config import settings as app_settings
import sqlalchemy


def create_vector_store() -> PGVectorStore:
    # PGVectorStore usa SQLAlchemy async internamente — richiede il driver asyncpg
    # La DSN sincrona viene convertita aggiungendo il prefisso +asyncpg
    async_dsn = app_settings.postgres_dsn.replace(
        "postgresql://", "postgresql+asyncpg://"
    )
    return PGVectorStore(
        connection_string=app_settings.postgres_dsn,
        async_connection_string=async_dsn,
        table_name="llamaindex_chunks",
        embed_dim=app_settings.embedding_dimension,
    )

def create_llamaindex_settings():
    Settings.llm = Ollama(
        model=app_settings.llm_model,
        temperature=0,
        request_timeout=120.0
    )
    Settings.embed_model = OllamaEmbedding(
        model_name=app_settings.embedding_model
    )
    Settings.chunk_size = app_settings.chunk_size
    Settings.chunk_overlap = app_settings.chunk_overlap