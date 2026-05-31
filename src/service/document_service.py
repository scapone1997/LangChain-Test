import logging
import io
from pypdf import PdfReader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from src.repository.elastic_repository import ElasticRepository
from src.repository.pgvector_repository import PgvectorRepository
from src.config import CHUNK_SIZE, CHUNK_OVERLAP

logger = logging.getLogger(__name__)


class DocumentService:

    def __init__(self, embedding_model, elastic: ElasticRepository, pgvector: PgvectorRepository):
        self.embedding_model = embedding_model
        self.elastic = elastic
        self.pgvector = pgvector

    def _parse_pdf(self, data: bytes) -> list[Document]:
        logger.info(f"Parsing PDF ({len(data)} bytes)")
        reader = PdfReader(io.BytesIO(data))
        pages = [
            Document(
                page_content=page.extract_text() or "",
                metadata={"page": i, "source": "upload"}
            )
            for i, page in enumerate(reader.pages)
        ]
        logger.info(f"Pagine estratte: {len(pages)}")
        return pages

    def _split(self, pages: list[Document]) -> list[Document]:
        logger.info(f"Splitting {len(pages)} pagine (chunk_size={CHUNK_SIZE}, overlap={CHUNK_OVERLAP})")
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP
        )
        chunks = splitter.split_documents(pages)
        logger.info(f"Chunks prodotti: {len(chunks)}")
        return chunks

    async def index_document(self, data: bytes, filename: str) -> int:
        logger.info(f"Inizio indicizzazione: {filename}")
        pages = self._parse_pdf(data)
        chunks = self._split(pages)

        # embeddings calcolati nel service, non nel repository
        embeddings = self.embedding_model.embed_documents(
            [chunk.page_content for chunk in chunks]
        )

        self.elastic.clear_index()
        self.pgvector.clear_table()
        self.elastic.save_chunks(chunks)
        self.pgvector.save_chunks(chunks, embeddings)  # passa i vettori già pronti

        logger.info(f"Indicizzazione completata: {filename} ({len(chunks)} chunks)")
        return len(chunks)