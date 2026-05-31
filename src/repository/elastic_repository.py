import logging
from elasticsearch import Elasticsearch
from elasticsearch.exceptions import NotFoundError
from src.config import ELASTIC_URL, ELASTIC_INDEX

logger = logging.getLogger(__name__)


class ElasticRepository:

    def __init__(self):
        self._client = Elasticsearch(ELASTIC_URL, request_timeout=30)

    def init_index(self):
        if self._client.indices.exists(index=ELASTIC_INDEX).body:
            return
        self._client.indices.create(
            index=ELASTIC_INDEX,
            mappings={
                "properties": {
                    "content": {"type": "text"},
                    "page": {"type": "integer"},
                    "source": {"type": "keyword"}
                }
            }
        )
        logger.info("Indice Elasticsearch creato")

    def clear_index(self):
        try:
            self._client.indices.delete(index=ELASTIC_INDEX)
        except NotFoundError:
            pass
        self.init_index()
        logger.info("Indice Elasticsearch ripulito")

    def save_chunks(self, chunks):
        logger.info(f"Salvataggio {len(chunks)} chunks su Elasticsearch")
        for i, chunk in enumerate(chunks):
            self._client.index(
                index=ELASTIC_INDEX,
                id=i,
                document={
                    "content": chunk.page_content,
                    "page": chunk.metadata.get("page"),
                    "source": chunk.metadata.get("source")
                }
            )
        self._client.indices.refresh(index=ELASTIC_INDEX)
        logger.info("Salvataggio Elasticsearch completato")

    def keyword_search(self, query: str, top_k: int) -> list[dict]:
        logger.info(f"Keyword search: '{query}' (top_k={top_k})")
        response = self._client.search(
            index=ELASTIC_INDEX,
            size=top_k,
            query={"match": {"content": query}}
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