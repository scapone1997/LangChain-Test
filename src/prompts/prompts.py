from llama_index.core import PromptTemplate

GENERAL_PROMPT = PromptTemplate(
    "Usa SOLO il contesto seguente per rispondere.\n"
    "Se la risposta non è presente nel contesto, rispondi: \"Non lo so dal documento.\"\n\n"
    "Informazioni di contesto:\n"
    "---------------------\n"
    "{context_str}\n"
    "---------------------\n"
    "Domanda: {query_str}\n"
    "Risposta: "
)