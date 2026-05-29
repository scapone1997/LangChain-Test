from src.config import PDF_PATH, TOP_K

from src.model.document_loader import load_pdf
from src.model.splitter import split_documents
from src.model.embeddings import create_embedding_model
from src.model.llm import create_llm

from src.model.pgvector_store import (
    init_pgvector_table,
    clear_pgvector_table,
    save_chunks_to_pgvector
)

from src.model.elastic_store import (
    clear_elastic_index,
    save_chunks_to_elastic
)

from src.controller.rag_pipeline import RagPipeline
from src.view.cli import CliView


def index_documents():
    """
    Indicizza il PDF sia su Elasticsearch sia su pgvector.
    """
    print("Caricamento PDF...")
    documents = load_pdf(PDF_PATH)

    print(f"Pagine caricate: {len(documents)}")

    print("Split in chunk...")
    chunks = split_documents(documents)

    print(f"Chunk creati: {len(chunks)}")

    embedding_model = create_embedding_model()

    print("Preparazione pgvector...")
    init_pgvector_table()
    clear_pgvector_table()

    print("Salvataggio embeddings su pgvector...")
    save_chunks_to_pgvector(
        chunks=chunks,
        embedding_model=embedding_model
    )

    print("Preparazione Elasticsearch...")
    clear_elastic_index()

    print("Salvataggio chunk su Elasticsearch...")
    save_chunks_to_elastic(chunks)

    return embedding_model


def main():
    """
    Entry point.
    """
    embedding_model = index_documents()

    llm = create_llm()

    rag_pipeline = RagPipeline(
        llm=llm,
        embedding_model=embedding_model,
        top_k=TOP_K
    )

    view = CliView()
    view.show_startup()

    while True:
        question = view.ask_question()

        if view.should_exit(question):
            break

        result = rag_pipeline.answer(question)

        view.show_answer(result["answer"])

        view.show_sources(result["sources"])


if __name__ == "__main__":
    main()