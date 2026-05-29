from langchain_ollama import ChatOllama

from src.config import LLM_MODEL


def create_llm():
    """
    Crea il modello LLM locale tramite Ollama.
    """
    return ChatOllama(
        model=LLM_MODEL,
        temperature=0
    )