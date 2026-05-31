import logging
from fastapi import APIRouter
from src.api.schemas import QueryRequest, QueryResponse, Source
from src.service.query_service import QueryService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/query", tags=["query"])


def make_router(query_service: QueryService) -> APIRouter:
    @router.post("", response_model=QueryResponse)
    async def query(request: QueryRequest):
        logger.info(f"Query ricevuta: {request.question}")
        result = query_service.answer(request.question)

        sources = [
            Source(
                page=s.get("page"),
                search_type=s.get("search_type"),
                score=float(s.get("score", 0))
            )
            for s in result["sources"]
        ]

        return QueryResponse(answer=result["answer"], sources=sources)

    return router