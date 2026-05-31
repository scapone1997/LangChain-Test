from src.core.embeddings import create_embedding_model
from src.core.llm import create_llm
from src.repository.elastic_repository import ElasticRepository
from src.repository.pgvector_repository import PgvectorRepository
from src.service.document_service import DocumentService
from src.service.query_service import QueryService

# istanze singleton
_elastic = ElasticRepository()
_pgvector = PgvectorRepository()
_embedding_model = create_embedding_model()
_llm = create_llm()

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


def get_document_service() -> DocumentService:
    return _document_service


def get_query_service() -> QueryService:
    return _query_service