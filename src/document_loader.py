from langchain_community.document_loaders import PyPDFLoader


def load_pdf(pdf_path: str):
    """
    Carica un PDF e restituisce le pagine come documenti LangChain.
    """
    loader = PyPDFLoader(pdf_path)
    return loader.load()