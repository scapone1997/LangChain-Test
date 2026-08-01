import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from src.api.schemas import QueryRequest, QueryResponse, Source
from src.service.notebook_service import NotebookNotFoundError, NotebookService
from src.service.query_service import QueryService
from src.api.dependencies import get_query_service, get_db_session, get_notebook_service, get_current_user

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/query", tags=["query"])


@router.post("", response_model=QueryResponse)
async def query(
    request: QueryRequest,
    query_service: QueryService = Depends(get_query_service),
    notebook_service: NotebookService = Depends(get_notebook_service),
    db: AsyncSession = Depends(get_db_session),
    user: dict = Depends(get_current_user)
):
    logger.info(f"Query ricevuta: {request.question}")

    try:
        await notebook_service.get(db, request.notebook_id, user["sub"])
    except NotebookNotFoundError:
        raise HTTPException(status_code=404, detail="Notebook non trovato")

    result = await query_service.answer(
        request.question, user["sub"], request.notebook_id, request.session_id, db
    )

    sources = [
        Source(
            page=s.get("page"),
            search_type=s.get("search_type"),
            score=float(s.get("score", 0))
        )
        for s in result["sources"]
    ]

    return QueryResponse(answer=result["answer"], sources=sources, session_id=result["session_id"])