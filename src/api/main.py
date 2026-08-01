import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.controller import (
    document_controller,
    query_controller,
    health_controller,
    user_controller,
    notebook_controller,
    chat_controller,
)
from src.api import dependencies

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    force=True
)

logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("elastic_transport").setLevel(logging.WARNING)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):

    # PRIMA del yield → eseguito all'AVVIO dell'app
    logger.info("Avvio RAG API: inizializzazione dipendenze...")
    dependencies.init_dependencies()
    logger.info("RAG API pronta a ricevere richieste")

    yield # ← qui l'app è "viva" e risponde alle richieste

    # DOPO il yield → eseguito allo SPEGNIMENTO dell'app
    # (chiusura connessioni, cleanup, ecc.)
    logger.info("Arresto RAG API in corso...")


app = FastAPI(title="RAG API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_controller.router)
app.include_router(document_controller.router)
app.include_router(query_controller.router)
app.include_router(user_controller.router)
app.include_router(notebook_controller.router)
app.include_router(chat_controller.router)