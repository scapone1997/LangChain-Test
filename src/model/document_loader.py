
import logging
from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader

from pypdf import PdfReader
from langchain_core.documents import Document
import io

logger = logging.getLogger(__name__)

def load_pdf(pdf_path: Path):
    logger.info(f"Caricamento PDF da disco: {pdf_path}")
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF non trovato: {pdf_path}")
    from langchain_community.document_loaders import PyPDFLoader
    loader = PyPDFLoader(str(pdf_path))
    pages = loader.load()
    logger.info(f"Pagine caricate: {len(pages)}")
    return pages

async def load_pdf_from_bytes(data: bytes) -> list[Document]:
    logger.info(f"Caricamento PDF da bytes ({len(data)} bytes)")
    reader = PdfReader(io.BytesIO(data))
    pages = []
    for i, page in enumerate(reader.pages):
        pages.append(Document(
            page_content=page.extract_text() or "",
            metadata={"page": i, "source": "upload"}
        ))
    logger.info(f"Pagine estratte: {len(pages)}")
    return pages