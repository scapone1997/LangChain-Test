import logging

from attr.validators import matches_re
from elasticsearch import Elasticsearch
from src.config import settings

logger = logging.getLogger(__name__)


class ElasticRepository:

    def __init__(self):
        self._client = Elasticsearch(settings.elastic_url, request_timeout=30)

    def init_index(self):
        if self._client.indices.exists(index=settings.elastic_index).body:
            return
        self._client.indices.create(
            index=settings.elastic_index,
            mappings={
                "properties": {
                    "content": {"type": "text"},
                    "page": {"type": "integer"},
                    "source": {"type": "keyword"},
                    "user_id": {"type": "keyword"}
                }
            }
        )
        logger.info("Indice Elasticsearch creato")

    def clear_chunks_by_user(self, user_id: str):
        self._client.delete_by_query(
            index=settings.elastic_index,
            query={"term": {"user_id": user_id}}
        )
        self._client.indices.refresh(index=settings.elastic_index)
        logger.info(f"Chunks Elasticsearch eliminati per user_id={user_id}")

    def save_chunks(self, chunks, user_id: str):
        logger.info(f"Salvataggio {len(chunks)} chunks su Elasticsearch per user_id={user_id}")
        for i, chunk in enumerate(chunks):
            self._client.index(
                index=settings.elastic_index,
                document={
                    "content": chunk.page_content,
                    "page": chunk.metadata.get("page"),
                    "source": chunk.metadata.get("source"),
                    "user_id": user_id
                }
            )
        self._client.indices.refresh(index=settings.elastic_index)
        logger.info("Salvataggio Elasticsearch completato")

    def keyword_search(self, query: str, top_k: int, user_id: str) -> list[dict]:
        logger.info(f"Keyword search: '{query}' (top_k={top_k}, user_id={user_id})")
        response = self._client.search(
            index=settings.elastic_index,
            size=top_k,
            query={
                "bool": {
                    "must": {"match": {"content": query}},
                    "filter": {"term": {"user_id": user_id}}
                }
            }
        )
        results = [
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
        logger.info(f"Keyword search: {len(results)} risultati")
        return results