from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_DIR = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ROOT_DIR / ".env",
        env_file_encoding="utf-8",
    )

    # Database
    postgres_dsn: str
    #elastic_url: str
    keycloak_url: str
    keycloak_admin_client_secret: str

    # Keycloak — statici
    keycloak_realm: str = "langchain-realm"
    keycloak_client_id: str = "frontend_client_id"
    keycloak_admin_client_id: str = "admin-cli"

    # Elastic
    elastic_index: str = "documents"

    # RAG
    llm_model: str = "qwen2.5:3b"
    embedding_model: str = "nomic-embed-text"
    chunk_size: int = 1000
    chunk_overlap: int = 200
    top_k: int = 4
    embedding_dimension: int = 768

    @property
    def async_postgres_dsn(self) -> str:
        return self.postgres_dsn.replace("postgresql://", "postgresql+asyncpg://")


settings = Settings()