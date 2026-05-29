from elasticsearch import Elasticsearch
from elasticsearch.exceptions import NotFoundError

from src.config import ELASTIC_URL, ELASTIC_INDEX


def get_elastic_client():
    """
    Crea il client Elasticsearch.
    """
    return Elasticsearch(
        ELASTIC_URL,
        request_timeout=30
    )


def init_elastic_index():
    """
    Crea l'indice Elasticsearch se non esiste.
    """
    es = get_elastic_client()

    if es.indices.exists(index=ELASTIC_INDEX).body:
        return

    es.indices.create(
        index=ELASTIC_INDEX,
        mappings={
            "properties": {
                "content": {"type": "text"},
                "page": {"type": "integer"},
                "source": {"type": "keyword"}
            }
        }
    )


def clear_elastic_index():
    """
    Cancella e ricrea l'indice Elasticsearch.
    """
    es = get_elastic_client()

    try:
        es.indices.delete(index=ELASTIC_INDEX)
    except NotFoundError:
        pass

    init_elastic_index()


def save_chunks_to_elastic(chunks):
    """
    Salva i chunk in Elasticsearch.
    """
    es = get_elastic_client()

    for index, chunk in enumerate(chunks):
        es.index(
            index=ELASTIC_INDEX,
            id=index,
            document={
                "content": chunk.page_content,
                "page": chunk.metadata.get("page"),
                "source": chunk.metadata.get("source")
            }
        )

    es.indices.refresh(index=ELASTIC_INDEX)


def keyword_search(query: str, top_k: int):
    """
    Cerca chunk usando full-text search BM25.
    """
    es = get_elastic_client()

    response = es.search(
        index=ELASTIC_INDEX,
        size=top_k,
        query={
            "match": {
                "content": query
            }
        }
    )

    return [
        {
            "id": hit["_id"],
            "content": hit["_source"]["content"],
            "page": hit["_source"].get("page"),
            "source": hit["_source"].get("source"),
            "score": hit["_score"],
            "search_type": "keyword"
        }
        for hit in response["hits"]["hits"]
    ]