from src.model.elastic_store import keyword_search
from src.model.pgvector_store import semantic_search
import logging

logger = logging.getLogger(__name__)

class RagPipeline:
    """
    Controller RAG.
    Usa hybrid retrieval:
    - Elasticsearch per keyword search
    - pgvector per semantic search
    """

    def __init__(self, llm, embedding_model, top_k: int):
        self.llm = llm
        self.embedding_model = embedding_model
        self.top_k = top_k

    def hybrid_retrieval(self, question: str):
        """
        Recupera risultati da Elasticsearch e pgvector.
        """
        keyword_results = keyword_search(
            query=question,
            top_k=self.top_k
        )

        semantic_results = semantic_search(
            query=question,
            embedding_model=self.embedding_model,
            top_k=self.top_k
        )

        return self.merge_results(
            keyword_results,
            semantic_results
        )

    def merge_results(self, keyword_results, semantic_results):
        """
        Unisce risultati keyword e semantic evitando duplicati.
        """
        merged = {}

        for result in keyword_results + semantic_results:
            key = result["content"]

            if key not in merged:
                merged[key] = result

        return list(merged.values())[: self.top_k]

    def build_context(self, results) -> str:
        """
        Costruisce il contesto da passare all'LLM.
        """
        return "\n\n".join(
            result["content"] for result in results
        )

    def build_prompt(self, context: str, question: str) -> str:
        """
        Costruisce il prompt finale.
        """
        return f"""
Usa SOLO il contesto seguente per rispondere.
Se la risposta non è presente nel contesto, rispondi: "Non lo so dal documento."

Contesto:
{context}

Domanda:
{question}
"""

    def answer(self, question: str):
        """
        Esegue la pipeline RAG completa.
        """
        results = self.hybrid_retrieval(question)

        context = self.build_context(results)

        prompt = self.build_prompt(
            context=context,
            question=question
        )

        response = self.llm.invoke(prompt)

        return {
            "answer": response.content,
            "sources": results
        }