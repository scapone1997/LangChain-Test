import logging
from fastapi import APIRouter, Depends
from src.api.schemas import QueryRequest, QueryResponse, Source
from src.service.query_service import QueryService
from src.api.dependencies import get_query_service, get_current_user

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/query", tags=["query"])


@router.post("", response_model=QueryResponse)
def query(
    request: QueryRequest,
    query_service: QueryService = Depends(get_query_service),
    user: dict = Depends(get_current_user)
):
    logger.info(f"Query ricevuta: {request.question}")
    result = query_service.answer(request.question, user["sub"])

    sources = [
        Source(
            page=s.get("page"),
            search_type=s.get("search_type"),
            score=float(s.get("score", 0))
        )
        for s in result["sources"]
    ]

    return QueryResponse(answer=result["answer"], sources=sources)