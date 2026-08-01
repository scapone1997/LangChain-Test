import logging
import uuid

from llama_index.core import VectorStoreIndex, StorageContext
from llama_index.core.vector_stores.types import ExactMatchFilter, FilterCondition, MetadataFilters
from llama_index.vector_stores.postgres import PGVectorStore
from sqlalchemy.ext.asyncio import AsyncSession

from src.config import settings as app_settings
from src.prompts.prompts import GENERAL_PROMPT
from src.service.chat_service import ChatService

logger = logging.getLogger(__name__)


class QueryService:

    def __init__(self, vector_store: PGVectorStore, chat_service: ChatService):
        self._vector_store = vector_store
        self._chat_service = chat_service

    async def answer(
        self,
        question: str,
        user_id: str,
        notebook_id: uuid.UUID,
        session_id: uuid.UUID | None,
        db: AsyncSession,
    ) -> dict:
        # Filtro per isolare i chunk dell'utente E del notebook selezionato
        filters = MetadataFilters(
            filters=[
                ExactMatchFilter(key="user_id", value=user_id),
                ExactMatchFilter(key="notebook_id", value=str(notebook_id)),
            ],
            condition=FilterCondition.AND,
        )

        storage_context = StorageContext.from_defaults(vector_store=self._vector_store)
        index = VectorStoreIndex.from_vector_store(
            self._vector_store,
            storage_context=storage_context
        )

        query_engine = index.as_query_engine(
            similarity_top_k=app_settings.top_k,
            filters=filters,
            text_qa_template=GENERAL_PROMPT
        )

        response = query_engine.query(question)

        sources = [
            {
                "page": node.metadata.get("page"),
                "source": node.metadata.get("source"),
                "score": node.score,
                "search_type": "semantic"
            }
            for node in response.source_nodes
        ]

        if not sources:
            logger.warning(
                f"Nessuna fonte trovata per la query nel notebook_id={notebook_id} "
                f"(notebook vuoto o nessun chunk pertinente)"
            )

        if session_id is None:
            chat_session = await self._chat_service.create_session(
                db, notebook_id, user_id, title=question[:60]
            )
        else:
            # Verifica che la sessione esista, appartenga all'utente e al notebook interrogato
            chat_session = await self._chat_service.get_session_in_notebook(
                db, session_id, notebook_id, user_id
            )

        await self._chat_service.add_message(db, chat_session.id, "user", question, None)
        await self._chat_service.add_message(db, chat_session.id, "assistant", str(response), sources)

        logger.info(
            f"Query risposta generata: user_id={user_id}, notebook_id={notebook_id}, "
            f"session_id={chat_session.id}, fonti={len(sources)}"
        )
        return {"answer": str(response), "sources": sources, "session_id": chat_session.id}
