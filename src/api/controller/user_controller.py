import logging
from fastapi import APIRouter, Depends
from src.api.dependencies import get_current_user, get_user_service
from src.api.schemas import UserUpdateRequest
from src.service.user_service import UserService
from src.config import settings


logger = logging.getLogger(__name__)
router = APIRouter(prefix="/user", tags=["utente"])


@router.get("/detail")
async def get_user_detail(
    user: dict = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service)
):
    logger.info(f"Informazioni utente: {user['sub']}")
    return await user_service.get_user_info(user['sub'])


@router.put("/detail")
async def update_user_detail(
    user_data: UserUpdateRequest,
    user: dict = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service)
) :
    
    logger.info(f"Aggiornamento utente: {user['sub']}")

    return await user_service.update_user(
        user_id=user["sub"],
        first_name=user_data.firstName,
        last_name=user_data.lastName,
        email=user_data.email
    )