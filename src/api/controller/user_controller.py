import logging
from fastapi import APIRouter, Depends
from src.api.dependencies import get_current_user
from src.api.schemas import UserUpdateRequest
from src.service.user_service import UserService
from src.config import KEYCLOAK_URL, KEYCLOAK_REALM, KEYCLOAK_ADMIN_CLIENT_ID, KEYCLOAK_ADMIN_CLIENT_SECRET


logger = logging.getLogger(__name__)
router = APIRouter(prefix="/user", tags=["utente"])

@router.put("/detail")
async def update_user_detail(
    user_data: UserUpdateRequest,
    user: dict = Depends(get_current_user)
) :
    
    logger.info(f"Aggiornamento utente: {user['sub']}")
    service = UserService(
        keycloak_url=KEYCLOAK_URL,
        realm=KEYCLOAK_REALM,
        admin_client_id=KEYCLOAK_ADMIN_CLIENT_ID,
        admin_client_secret=KEYCLOAK_ADMIN_CLIENT_SECRET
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
         keycloak_url=KEYCLOAK_URL,
        realm=KEYCLOAK_REALM,
        admin_client_id=KEYCLOAK_ADMIN_CLIENT_ID,
        admin_client_secret=KEYCLOAK_ADMIN_CLIENT_SECRET
    )

    return await service.get_user_info(user['sub'])