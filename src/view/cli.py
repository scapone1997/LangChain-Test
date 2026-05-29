class CliView:
    """
    View da terminale.
    """

    EXIT_COMMANDS = {"exit", "quit", "/bye"}

    def show_startup(self):
        print("\nRAG locale pronto.")
        print("Retrieval: Elasticsearch + pgvector")
        print("Scrivi 'exit' per uscire.")

    def ask_question(self) -> str:
        return input("\nDomanda: ")

    def should_exit(self, text: str) -> bool:
        return text.lower().strip() in self.EXIT_COMMANDS

    def show_answer(self, answer: str):
        print("\nRisposta:\n")
        print(answer)

    def show_sources(self, sources):
        print("\nFonti usate:")

        for source in sources:
            print(
                f"- pagina {source.get('page')} "
                f"| tipo: {source.get('search_type')} "
                f"| score: {source.get('score')}"
            )