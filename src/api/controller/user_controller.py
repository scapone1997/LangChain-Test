import logging
from fastapi import APIRouter, Depends
from src.api.dependencies import get_current_user
from src.api.schemas import UserUpdateRequest
from src.service.user_service import UserService
from src.config import settings


logger = logging.getLogger(__name__)
router = APIRouter(prefix="/user", tags=["utente"])

@router.put("/detail")
async def update_user_detail(
    user_data: UserUpdateRequest,
    user: dict = Depends(get_current_user)
) :
    
    logger.info(f"Aggiornamento utente: {user['sub']}")
    service = UserService(
        keycloak_url=settings.keycloak_url,
        realm=settings.keycloak_realm,
        admin_client_id=settings.keycloak_admin_client_id,
        admin_client_secret=settings.keycloak_admin_client_secret
    )

    return await service.update_user(
        user_id=user["sub"],
        first_name=user_data.firstName,
        last_name=user_data.lastName,
        email=user_data.email
    )

@router.get("/detail")
async def get_user_detail(
    user: dict = Depends(get_current_user)
):
    logger.info(f"Informazioni utente: {user['sub']}")

    service = UserService(
        keycloak_url=settings.keycloak_url,
        realm=settings.keycloak_realm,
        admin_client_id=settings.keycloak_admin_client_id,
        admin_client_secret=settings.keycloak_admin_client_secret
    )

    return await service.get_user_info(user['sub'])