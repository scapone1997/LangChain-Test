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
        logger.debug("Richiesta token amministrativo Keycloak")
        # Endpoint OAuth2 di Keycloak utilizzato per ottenere un token amministrativo tramite client credentials
        url = f"{self.keycloak_url}/realms/master/protocol/openid-connect/token"

        async with httpx.AsyncClient() as client:
            r = await client.post(
                url,
                data={
                    "grant_type": "client_credentials",
                    "client_id": self.admin_client_id,
                    "client_secret": self.admin_client_secret,
                }
            )

            # Sollevo eccezione in caso di errore HTTP (4xx/5xx)
            r.raise_for_status()

            # Restituisco il token JWT da usare nelle API admin di Keycloak
            return r.json()["access_token"]
        
    
    async def get_user_info(
            self,
            user_id: str
    ):
        logger.info(f"Prelevamento info da Keycloak per user {user_id}")
        
        admin_token = await self._get_admin_token()
        url = f"{self.keycloak_url}/admin/realms/{self.realm}/users/{user_id}"

        async with httpx.AsyncClient() as client:
            r = await client.get(
                url,
                headers={
                    "Authorization": f"Bearer {admin_token}"
                }
            )

            r.raise_for_status()
            data = r.json()

            return {
                "firstName": data.get("firstName", ""),
                "lastName": data.get("lastName", ""),
                "email": data.get("email", ""),
            }


    async def update_user(
        self,
        user_id: str,
        first_name: str,
        last_name: str,
        email: str
    ) :
        logger.info(f"Aggiornamento utente {user_id}")

        # Recupero del token amministrativo necessario per accedere alle API admin di Keycloak
        admin_token = await self._get_admin_token()

        # Endpoint admin per la modifica di un utente esistente
        url = f"{self.keycloak_url}/admin/realms/{self.realm}/users/{user_id}"

        async with httpx.AsyncClient() as client:
            r = await client.put(
                url,
                json={
                    "firstName": first_name,
                    "lastName": last_name,
                    "email": email
                },
                headers={
                    "Authorization": f"Bearer {admin_token}"
                }
            )

            # Verifico che l'aggiornamento sia andato a buon fine
            r.raise_for_status()

            logger.info(f"Utente {user_id} aggiornato con successo")

        return await self.get_user_info(user_id=user_id)