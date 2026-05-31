import logging
from fastapi import FastAPI, Depends
from src.api.controller import document_controller, query_controller, health_controller
from src.api.dependencies import _elastic, _pgvector, get_current_user
from fastapi.middleware.cors import CORSMiddleware

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    force=True
)
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("elastic_transport").setLevel(logging.WARNING)


app = FastAPI(title="RAG API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup():
    _elastic.init_index()
    _pgvector.init_table()

app.include_router(health_controller.router)
app.include_router(document_controller.router, dependencies=[Depends(get_current_user)])
app.include_router(query_controller.router, dependencies=[Depends(get_current_user)])