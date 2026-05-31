from fastapi import APIRouter

from src.api.schemas import QueryRequest, QueryResponse, Source
from src.controller.rag_pipeline import RagPipeline
from src.model.embeddings import create_embedding_model
from src.model.llm import create_llm
from src.config import TOP_K

router = APIRouter(prefix="/query", tags=["query"])

# Inizializzati una volta sola all'avvio
_llm = create_llm()
_embedding_model = create_embedding_model()
_pipeline = RagPipeline(llm=_llm, embedding_model=_embedding_model, top_k=TOP_K)


@router.post("", response_model=QueryResponse)
async def query(request: QueryRequest):
    result = _pipeline.answer(request.question)

    sources = [
        Source(
            page=s.get("page"),
            search_type=s.get("search_type"),
            score=float(s.get("score", 0))
        )
        for s in result["sources"]
    ]

    return QueryResponse(answer=result["answer"], sources=sources)