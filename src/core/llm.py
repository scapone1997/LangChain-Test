from langchain_ollama import ChatOllama
from src.config import settings

def create_llm():
    return ChatOllama(model=settings.llm_model, temperature=0)