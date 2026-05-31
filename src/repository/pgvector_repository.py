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

    def init_table(self):
        with self._get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")
                cur.execute(f"""
                    CREATE TABLE IF NOT EXISTS document_chunks (
                        id SERIAL PRIMARY KEY,
                        content TEXT NOT NULL,
                        page INTEGER,
                        source TEXT,
                        embedding VECTOR({EMBEDDING_DIMENSION})
                    );
                """)
            conn.commit()
        logger.info("Tabella pgvector pronta")

    def clear_table(self):
        with self._get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM document_chunks;")
            conn.commit()
        logger.info("Tabella pgvector svuotata")

    def save_chunks(self, chunks, embeddings: list):
        logger.info(f"Salvataggio {len(chunks)} chunks su pgvector")
        with self._get_connection() as conn:
            with conn.cursor() as cur:
                for chunk, embedding in zip(chunks, embeddings):
                    cur.execute(
                        "INSERT INTO document_chunks (content, page, source, embedding) VALUES (%s, %s, %s, %s)",
                        (chunk.page_content, chunk.metadata.get("page"), chunk.metadata.get("source"), embedding)
                    )
            conn.commit()
        logger.info("Salvataggio pgvector completato")

    def semantic_search(self, query_embedding: list, top_k: int) -> list[dict]:
        logger.info(f"Semantic search (top_k={top_k})")
        with self._get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT id, content, page, source, embedding <=> %s::vector AS distance
                    FROM document_chunks
                    ORDER BY embedding <=> %s::vector
                    LIMIT %s;
                    """,
                    (query_embedding, query_embedding, top_k)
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