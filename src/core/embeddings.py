from langchain_ollama import OllamaEmbeddings
from src.config import EMBEDDING_MODEL

def create_embedding_model():
    return OllamaEmbeddings(model=EMBEDDING_MODEL)