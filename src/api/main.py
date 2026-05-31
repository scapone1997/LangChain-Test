import logging
from fastapi import FastAPI
from src.core.embeddings import create_embedding_model
from src.core.llm import create_llm
from src.repository.elastic_repository import ElasticRepository
from src.repository.pgvector_repository import PgvectorRepository
from src.service.document_service import DocumentService
from src.service.query_service import QueryService
from src.api.controller import document_controller, query_controller, health_controller

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    force=True
)

logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("elastic_transport").setLevel(logging.WARNING)

# Istanze condivise
_embedding_model = create_embedding_model()
_llm = create_llm()
_elastic = ElasticRepository()
_pgvector = PgvectorRepository()

# Services
_document_service = DocumentService(
    embedding_model=_embedding_model,
    elastic=_elastic,
    pgvector=_pgvector
)
_query_service = QueryService(
    llm=_llm,
    embedding_model=_embedding_model,
    elastic=_elastic,
    pgvector=_pgvector
)

app = FastAPI(title="RAG API", version="1.0.0")

@app.on_event("startup")
async def startup():
    _elastic.init_index()
    _pgvector.init_table()

app.include_router(health_controller.router)
app.include_router(document_controller.make_router(_document_service))
app.include_router(query_controller.make_router(_query_service))