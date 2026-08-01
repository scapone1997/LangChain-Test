import logging

from src.core.llamaindex import create_vector_store, create_llamaindex_settings
from src.db.session import get_db_session
from src.service.chat_service import ChatService
from src.service.document_service import DocumentService
from src.service.notebook_service import NotebookService
from src.service.query_service import QueryService
from src.service.user_service import UserService
import httpx
from jose import jwt, JWTError
from fastapi import HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from src.config import settings

logger = logging.getLogger(__name__)

_document_service: DocumentService = None
_query_service: QueryService = None
_user_service: UserService = None
_notebook_service: NotebookService = None
_chat_service: ChatService = None


def init_dependencies():
    global _document_service, _query_service, _user_service, _notebook_service, _chat_service

    create_llamaindex_settings()
    vector_store = create_vector_store()

    _notebook_service = NotebookService()
    _chat_service = ChatService()

    _document_service = DocumentService(vector_store=vector_store)
    _query_service = QueryService(vector_store=vector_store, chat_service=_chat_service)

    _user_service = UserService(
        keycloak_url=settings.keycloak_url,
        realm=settings.keycloak_realm,
        admin_client_id=settings.keycloak_admin_client_id,
        admin_client_secret=settings.keycloak_admin_client_secret
    )

    logger.info(
        f"Dipendenze inizializzate: vector store, servizi RAG e servizio utente "
        f"(Keycloak realm={settings.keycloak_realm})"
    )


def get_document_service() -> DocumentService:
    return _document_service


def get_query_service() -> QueryService:
    return _query_service


def get_user_service() -> UserService:
    return _user_service


def get_notebook_service() -> NotebookService:
    return _notebook_service


def get_chat_service() -> ChatService:
    return _chat_service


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

    except JWTError as exc:
        # Token assente, scaduto o falsificato → blocca la richiesta
        logger.warning(f"Autenticazione fallita: token JWT non valido ({exc})")
        raise HTTPException(status_code=401, detail="Token non valido")