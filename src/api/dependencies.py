from src.core.embeddings import create_embedding_model
from src.core.llm import create_llm
from src.repository.elastic_repository import ElasticRepository
from src.repository.pgvector_repository import PgvectorRepository
from src.service.document_service import DocumentService
from src.service.query_service import QueryService
from src.service.user_service import UserService
import httpx
from jose import jwt, JWTError
from fastapi import HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from src.config import settings

_elastic: ElasticRepository = None
_pgvector: PgvectorRepository = None
_embedding_model = None
_llm = None
_document_service: DocumentService = None
_query_service: QueryService = None
_user_service: UserService = None


def init_infrastructure():
    _elastic.init_index()
    _pgvector.check_if_table_exists()


def init_dependencies():
    global _elastic, _pgvector, _embedding_model, _llm, _document_service, _query_service, _user_service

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

    _user_service = UserService(
        keycloak_url=settings.keycloak_url,
        realm=settings.keycloak_realm,
        admin_client_id=settings.keycloak_admin_client_id,
        admin_client_secret=settings.keycloak_admin_client_secret
    )


def get_document_service() -> DocumentService:
    return _document_service


def get_query_service() -> QueryService:
    return _query_service

def get_user_service() -> UserService:
    return _user_service


security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Security(security)
) -> dict:
    # Estrae il token JWT dall'header "Authorization: Bearer <token>"
    token = credentials.credentials
    try:
        # Recupera le chiavi pubbliche da Keycloak per verificare la firma del token
        jwks_url = f"{settings.keycloak_url}/realms/{settings.keycloak_realm}/protocol/openid-connect/certs"
        async with httpx.AsyncClient() as client:
            r = await client.get(jwks_url)
            jwks = r.json()

        # Verifica firma, scadenza e audience del token — lancia JWTError se non valido
        payload = jwt.decode(token, jwks, algorithms=["RS256"], audience=settings.keycloak_client_id)

        # Restituisce il payload decodificato (contiene sub, email, ruoli, ecc.)
        return payload

    except JWTError:
        # Token assente, scaduto o falsificato → blocca la richiesta
        raise HTTPException(status_code=401, detail="Token non valido")