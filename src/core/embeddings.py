from langchain_ollama import OllamaEmbeddings
from src.config import settings

def create_embedding_model():
    return OllamaEmbeddings(model=settings.embedding_model)