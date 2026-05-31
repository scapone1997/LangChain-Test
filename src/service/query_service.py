import logging
from src.repository.elastic_repository import ElasticRepository
from src.repository.pgvector_repository import PgvectorRepository
from src.config import TOP_K

logger = logging.getLogger(__name__)


class QueryService:

    def __init__(self, llm, embedding_model, elastic: ElasticRepository, pgvector: PgvectorRepository):
        self.llm = llm
        self.embedding_model = embedding_model
        self.elastic = elastic
        self.pgvector = pgvector

    def _hybrid_retrieval(self, question: str) -> list[dict]:
        keyword_results = self.elastic.keyword_search(question, TOP_K)
        semantic_results = self.pgvector.semantic_search(question, self.embedding_model, TOP_K)

        merged = {}
        for result in keyword_results + semantic_results:
            key = result["content"]
            if key not in merged:
                merged[key] = result

        return list(merged.values())[:TOP_K]

    def _build_prompt(self, context: str, question: str) -> str:
        return f"""
Usa SOLO il contesto seguente per rispondere.
Se la risposta non è presente nel contesto, rispondi: "Non lo so dal documento."

Contesto:
{context}

Domanda:
{question}
"""

    def answer(self, question: str) -> dict:
        logger.info(f"Query: '{question}'")
        results = self._hybrid_retrieval(question)
        context = "\n\n".join(r["content"] for r in results)
        prompt = self._build_prompt(context, question)

        logger.info("Invio prompt all'LLM")
        response = self.llm.invoke(prompt)
        logger.info("Risposta LLM ricevuta")

        return {"answer": response.content, "sources": results}