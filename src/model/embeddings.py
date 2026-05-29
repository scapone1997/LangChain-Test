from langchain_ollama import OllamaEmbeddings

from src.config import EMBEDDING_MODEL


def create_embedding_model():
    """
    Crea il modello embeddings locale tramite Ollama.
    """
    return OllamaEmbeddings(
        model=EMBEDDING_MODEL
    )