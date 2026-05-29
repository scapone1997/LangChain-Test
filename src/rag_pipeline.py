def build_context(docs):
    """
    Unisce i chunk recuperati in un unico contesto testuale.
    """
    return "\n\n".join(
        doc.page_content for doc in docs
    )


def build_prompt(context: str, question: str):
    """
    Costruisce il prompt RAG.
    """
    return f"""
            Usa SOLO il contesto seguente per rispondere.
            Se la risposta non è presente nel contesto, di' che non lo sai.

            Contesto:
            {context}

            Domanda:
            {question}
    """


def answer_question(llm, retriever, question: str):
    """
    Esegue il flusso RAG:
    domanda -> retrieval -> prompt -> risposta LLM.
    """
    docs = retriever.invoke(question)

    context = build_context(docs)

    prompt = build_prompt(context, question)

    response = llm.invoke(prompt)

    return response.content, docs