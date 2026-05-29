from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import Chroma

from langchain_text_splitters import RecursiveCharacterTextSplitter

from langchain_ollama import ChatOllama
from langchain_ollama import OllamaEmbeddings


PDF_PATH = "C:\\Users\\simoc\\Downloads\\Regio Decreto 30 gennaio 1941, n. 12 - 20251007.pdf"

CHROMA_PATH = "./chroma_db"


def load_documents(pdf_path: str):

    loader = PyPDFLoader(pdf_path)

    return loader.load()


def split_documents(documents):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    return splitter.split_documents(documents)


def create_vector_db(chunks):

    embeddings = OllamaEmbeddings(
        model="nomic-embed-text"
    )

    vector_db = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=CHROMA_PATH
    )

    return vector_db


def create_retriever(vector_db):

    return vector_db.as_retriever(
        search_kwargs={"k": 4}
    )


def create_llm():

    return ChatOllama(
        model="qwen2.5:3b",
        temperature=0
    )


def ask_question(llm, retriever):

    while True:

        question = input("\nDomanda: ")

        if question.lower() in ["exit", "quit", "/bye"]:
            break

        docs = retriever.invoke(question)

        context = "\n\n".join(
            [doc.page_content for doc in docs]
        )

        prompt = f"""
Usa SOLO il contesto seguente per rispondere.

Contesto:
{context}

Domanda:
{question}
"""

        response = llm.invoke(prompt)

        print("\nRisposta:\n")

        print(response.content)

        print("\nPagine usate:")

        for doc in docs:

            page = doc.metadata.get("page", "N/A")

            print(f"- pagina {page}")


def main():

    print("Caricamento PDF...")

    documents = load_documents(PDF_PATH)

    print(f"Pagine caricate: {len(documents)}")

    print("Divisione in chunk...")

    chunks = split_documents(documents)

    print(f"Chunk creati: {len(chunks)}")

    print("Creazione vector DB...")

    vector_db = create_vector_db(chunks)

    retriever = create_retriever(vector_db)

    llm = create_llm()

    print("\nRAG locale pronto.")

    ask_question(llm, retriever)


if __name__ == "__main__":

    main()