import logging
import httpx

logger = logging.getLogger(__name__)

class UserService:

    def __init__(self, keycloak_url: str, realm: str, admin_client_id: str, admin_client_secret: str):
        self.keycloak_url = keycloak_url
        self.realm = realm
        self.admin_client_id = admin_client_id
        self.admin_client_secret = admin_client_secret

    async def _get_admin_token(self) -> str:
        url = f"{self.keycloak_url}/realms/master/protocol/openid-connect/token"
        async with httpx.AsyncClient() as client:
            r = await client.post(url,
                data={
                    "grant_type": "client_credentials",
                    "client_id": self.admin_client_id,
                    "client_secret": self.admin_client_secret,
                }
             )
            r.raise_for_status()
            return r.json()["access_token"]

    async def update_user(self, user_id: str, given_name: str, family_name: str, email: str):
        logger.info(f"Aggiornamento utente {user_id}")
        admin_token = await self._get_admin_token()
        url = f"{self.keycloak_url}/admin/realms/{self.realm}/users/{user_id}"
        async with httpx.AsyncClient() as client:
            r = await client.put(url,
                json={
                    "firstName": given_name,
                    "lastName": family_name,
                    "email": email
                },
                headers={"Authorization": f"Bearer {admin_token}"}        
            )
            r.raise_for_status()
            logger.info(f"Utente {user_id} aggiornato con successo")