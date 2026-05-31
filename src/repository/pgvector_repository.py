import logging
import psycopg
from pgvector.psycopg import register_vector
from src.config import POSTGRES_DSN, EMBEDDING_DIMENSION

logger = logging.getLogger(__name__)


class PgvectorRepository:

    def _get_connection(self):
        return psycopg.connect(POSTGRES_DSN)

    def init_table(self):
        with self._get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")
            conn.commit()
            register_vector(conn)
            with conn.cursor() as cur:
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

    def save_chunks(self, chunks, embedding_model):
        logger.info(f"Salvataggio {len(chunks)} chunks su pgvector")
        with self._get_connection() as conn:
            register_vector(conn)
            with conn.cursor() as cur:
                for chunk in chunks:
                    embedding = embedding_model.embed_query(chunk.page_content)
                    cur.execute(
                        """
                        INSERT INTO document_chunks (content, page, source, embedding)
                        VALUES (%s, %s, %s, %s)
                        """,
                        (
                            chunk.page_content,
                            chunk.metadata.get("page"),
                            chunk.metadata.get("source"),
                            embedding
                        )
                    )
            conn.commit()
        logger.info("Salvataggio pgvector completato")

    def semantic_search(self, query: str, embedding_model, top_k: int) -> list[dict]:
        logger.info(f"Semantic search: '{query}' (top_k={top_k})")
        query_embedding = embedding_model.embed_query(query)
        with self._get_connection() as conn:
            register_vector(conn)
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT id, content, page, source, embedding <=> %s AS distance
                    FROM document_chunks
                    ORDER BY embedding <=> %s
                    LIMIT %s;
                    """,
                    (query_embedding, query_embedding, top_k)
                )
                rows = cur.fetchall()
        results = [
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
        logger.info(f"Semantic search: {len(results)} risultati")
        return results