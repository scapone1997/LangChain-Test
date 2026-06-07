import logging
from src.repository.elastic_repository import ElasticRepository
from src.repository.pgvector_repository import PgvectorRepository
from src.config import settings
from src.prompts.prompts import GENERAL_PROMPT

logger = logging.getLogger(__name__)


class QueryService:

    def __init__(self, llm, embedding_model, elastic: ElasticRepository, pgvector: PgvectorRepository):
        self.llm = llm
        self.embedding_model = embedding_model
        self.elastic = elastic
        self.pgvector = pgvector

    def _hybrid_retrieval(self, question: str, user_id: str) -> list[dict]:
        query_embedding = self.embedding_model.embed_query(question)

        keyword_results = self.elastic.keyword_search(question, settings.top_k, user_id)
        semantic_results = self.pgvector.semantic_search(query_embedding, settings.top_k, user_id)

        merged = {}
        for result in keyword_results + semantic_results:
            key = result["content"]
            if key not in merged:
                merged[key] = result

        return list(merged.values())[:settings.top_k]

    def answer(self, question: str, user_id: str) -> dict:
        logger.info(f"Query: '{question}' per user_id={user_id}")
        results = self._hybrid_retrieval(question, user_id)
        context = "\n\n".join(r["content"] for r in results)
        prompt = GENERAL_PROMPT.format(context=context, question=question)

        logger.info("Invio prompt all'LLM")
        response = self.llm.invoke(prompt)
        logger.info("Risposta LLM ricevuta")

        return {"answer": response.content, "sources": results}