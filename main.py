from src.config import PDF_PATH, TOP_K
from src.document_loader import load_pdf
from src.splitter import split_documents
from src.vector_store import create_vector_db, create_retriever
from src.llm import create_llm
from src.rag_pipeline import answer_question


def print_sources(docs):
    """
    Stampa le pagine usate dal retriever.
    """
    print("\nPagine usate:")

    for doc in docs:
        page = doc.metadata.get("page", "N/A")
        print(f"- pagina {page}")


def chat_loop(llm, retriever):
    """
    Ciclo interattivo per fare domande al documento.
    """
    while True:
        question = input("\nDomanda: ")

        if question.lower() in ["exit", "quit", "/bye"]:
            break

        answer, docs = answer_question(
            llm=llm,
            retriever=retriever,
            question=question
        )

        print("\nRisposta:\n")
        print(answer)

        print_sources(docs)


def main():
    """
    Punto di ingresso del programma.
    """
    print("Caricamento PDF...")
    documents = load_pdf(PDF_PATH)

    print(f"Pagine caricate: {len(documents)}")

    print("Divisione in chunk...")
    chunks = split_documents(documents)

    print(f"Chunk creati: {len(chunks)}")

    print("Creazione vector DB...")
    vector_db = create_vector_db(chunks)

    retriever = create_retriever(
        vector_db=vector_db,
        top_k=TOP_K
    )

    llm = create_llm()

    print("\nRAG locale pronto.")
    print("Scrivi 'exit' per uscire.")

    chat_loop(llm, retriever)


if __name__ == "__main__":
    main()