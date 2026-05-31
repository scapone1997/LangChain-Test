import logging
import psycopg
from pgvector.psycopg import register_vector

from src.config import POSTGRES_DSN, EMBEDDING_DIMENSION

logger = logging.getLogger(__name__)

def get_connection():
    """
    Crea una connessione PostgreSQL.
    Non registra subito pgvector perché l'estensione potrebbe non esistere ancora.
    """
    return psycopg.connect(POSTGRES_DSN)


def init_pgvector_table():
    """
    Attiva pgvector e crea la tabella dei chunk.
    """
    with get_connection() as conn:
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


def clear_pgvector_table():
    """
    Svuota la tabella prima di reindicizzare.
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM document_chunks;")

        conn.commit()


def save_chunks_to_pgvector(chunks, embedding_model):
    """
    Salva chunk, metadati ed embedding in PostgreSQL.
    """

    logger.info(f"Salvataggio {len(chunks)} chunks su pgvector")
    with get_connection() as conn:
        register_vector(conn)

        with conn.cursor() as cur:
            for chunk in chunks:
                embedding = embedding_model.embed_query(
                    chunk.page_content
                )

                cur.execute(
                    """
                    INSERT INTO document_chunks (
                        content,
                        page,
                        source,
                        embedding
                    )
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


def semantic_search(query: str, embedding_model, top_k: int):
    """
    Cerca i chunk semanticamente più simili usando pgvector.
    Minore distance = maggiore similarità.
    """
    logger.info(f"Semantic search: '{query}' (top_k={top_k})")
    query_embedding = embedding_model.embed_query(query)

    with get_connection() as conn:
        register_vector(conn)

        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    id,
                    content,
                    page,
                    source,
                    embedding <=> %s AS distance
                FROM document_chunks
                ORDER BY embedding <=> %s
                LIMIT %s;
                """,
                (
                    query_embedding,
                    query_embedding,
                    top_k
                )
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