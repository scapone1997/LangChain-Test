from langchain_community.vectorstores import Chroma
from langchain_ollama import OllamaEmbeddings

from src.config import CHROMA_PATH, EMBEDDING_MODEL


def create_vector_db(chunks):
    """
    Crea un database vettoriale Chroma partendo dai chunk.
    """
    embeddings = OllamaEmbeddings(
        model=EMBEDDING_MODEL
    )

    vector_db = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=CHROMA_PATH
    )

    return vector_db


def create_retriever(vector_db, top_k: int):
    """
    Crea il retriever per cercare i chunk più rilevanti.
    """
    return vector_db.as_retriever(
        search_kwargs={"k": top_k}
    )