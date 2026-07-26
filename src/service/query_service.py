import logging
from llama_index.core import VectorStoreIndex, StorageContext
from llama_index.core.vector_stores.types import MetadataFilters, ExactMatchFilter
from llama_index.vector_stores.postgres import PGVectorStore
from src.prompts.prompts import GENERAL_PROMPT

logger = logging.getLogger(__name__)


class QueryService:

    def __init__(self, vector_store: PGVectorStore):
        self._vector_store = vector_store


    def answer(self, question: str, user_id: str) -> dict:
        # Filtro per isolare i chunk dell'utente
        filters = MetadataFilters(filters=[
            ExactMatchFilter(key="user_id", value=user_id)
        ])

        storage_context = StorageContext.from_defaults(vector_store=self._vector_store)
        index = VectorStoreIndex.from_vector_store(
            self._vector_store,
            storage_context=storage_context
        )

        query_engine = index.as_query_engine(
            similarity_top_k=5,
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

        logger.info(f"Query risposta generata per user_id={user_id}")
        return {"answer": str(response), "sources":sources}