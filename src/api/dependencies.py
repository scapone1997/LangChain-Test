from src.core.embeddings import create_embedding_model
from src.core.llm import create_llm
from src.repository.elastic_repository import ElasticRepository
from src.repository.pgvector_repository import PgvectorRepository
from src.service.document_service import DocumentService
from src.service.query_service import QueryService
import httpx
from jose import jwt, JWTError
from fastapi import HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from src.config import KEYCLOAK_URL, KEYCLOAK_REALM, KEYCLOAK_CLIENT_ID

_elastic: ElasticRepository = None
_pgvector: PgvectorRepository = None
_embedding_model = None
_llm = None
_document_service: DocumentService = None
_query_service: QueryService = None


def init_dependencies():
    global _elastic, _pgvector, _embedding_model, _llm, _document_service, _query_service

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


security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Security(security)
) -> dict:
    # Estrae il token JWT dall'header "Authorization: Bearer <token>"
    token = credentials.credentials
    try:
        # Recupera le chiavi pubbliche da Keycloak per verificare la firma del token
        jwks_url = f"{KEYCLOAK_URL}/realms/{KEYCLOAK_REALM}/protocol/openid-connect/certs"
        async with httpx.AsyncClient() as client:
            r = await client.get(jwks_url)
            jwks = r.json()

        # Verifica firma, scadenza e audience del token — lancia JWTError se non valido
        payload = jwt.decode(token, jwks, algorithms=["RS256"], audience=KEYCLOAK_CLIENT_ID)

        # Restituisce il payload decodificato (contiene sub, email, ruoli, ecc.)
        return payload

    except JWTError:
        # Token assente, scaduto o falsificato → blocca la richiesta
        raise HTTPException(status_code=401, detail="Token non valido")