from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader


def load_pdf(pdf_path: Path):
    """
    Carica un PDF e restituisce le pagine come Document.
    """
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF non trovato: {pdf_path}")

    loader = PyPDFLoader(str(pdf_path))
    return loader.load()