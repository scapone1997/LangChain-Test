import logging
from fastapi import FastAPI
from src.api.routers import documents, query, health
from src.model.elastic_store import init_elastic_index
from src.model.pgvector_store import init_pgvector_table

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    force=True  # <-- sovrascrive la config di uvicorn
)

app = FastAPI(title="RAG API", version="1.0.0")

@app.on_event("startup")
async def startup():
    init_elastic_index()
    init_pgvector_table()

app.include_router(documents.router)
app.include_router(query.router)
app.include_router(health.router)