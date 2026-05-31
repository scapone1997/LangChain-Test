import logging
import psycopg
from pgvector.psycopg import register_vector
from src.config import POSTGRES_DSN, EMBEDDING_DIMENSION

logger = logging.getLogger(__name__)


class PgvectorRepository:

    def _get_connection(self):
        conn = psycopg.connect(POSTGRES_DSN)
        register_vector(conn)
        return conn

    def check_if_table_exists(self):
        with self._get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                            SELECT EXISTS (SELECT
                                           FROM information_schema.tables
                                           WHERE table_name = 'document_chunks');
                            """)
                exists = cur.fetchone()[0]
        logger.info(f"Tabella document_chunks esistente: {exists}")
        return exists

    def save_chunks(self, chunks, embeddings: list, user_id: str):
        logger.info(f"Salvataggio {len(chunks)} chunks su pgvector per user_id={user_id}")
        with self._get_connection() as conn:
            with conn.cursor() as cur:
                for chunk, embedding in zip(chunks, embeddings):
                    cur.execute(
                        "INSERT INTO document_chunks (content, page, source, embedding, user_id) VALUES (%s, %s, %s, %s, %s)",
                        (chunk.page_content, chunk.metadata.get("page"), chunk.metadata.get("source"), embedding, user_id)
                    )
            conn.commit()
        logger.info("Salvataggio pgvector completato")

    def semantic_search(self, query_embedding: list, top_k: int, user_id: str) -> list[dict]:
        logger.info(f"Semantic search (top_k={top_k}, user_id={user_id})")
        with self._get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT id, content, page, source, embedding <=> %s::vector AS distance
                    FROM document_chunks
                    WHERE user_id = %s
                    ORDER BY embedding <=> %s::vector
                    LIMIT %s;
                    """,
                    (query_embedding, user_id, query_embedding, top_k)
                )
                rows = cur.fetchall()
        return [
            {
                "id": row[0],
                "content": row[1],
                "page": row[2],
                "source": row[3],
                "score": float(row[4]),
                "search_type": "semantic"
            }
            for row in rows
        ]