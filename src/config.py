from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent.parent

PDF_PATH = ROOT_DIR / "documenti" / "Regio Decreto 30 gennaio 1941, n. 12 - 20251007.pdf"

LLM_MODEL = "qwen2.5:3b"
EMBEDDING_MODEL = "nomic-embed-text"

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
TOP_K = 4

POSTGRES_DSN = "postgresql://admin:admin@localhost:5432/ragdb"

ELASTIC_URL = "http://localhost:9200"
ELASTIC_INDEX = "documents"

EMBEDDING_DIMENSION = 768

KEYCLOAK_URL = "http://localhost:8080"
KEYCLOAK_REALM = "langchain-realm"
KEYCLOAK_CLIENT_ID = "frontend_client_id"

KEYCLOAK_ADMIN_CLIENT_ID="admin-cli"
KEYCLOAK_ADMIN_CLIENT_SECRET="GYhHENFFh9XxbmPQfWzV9NS2th8R5wSi"
