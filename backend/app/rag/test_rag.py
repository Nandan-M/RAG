from backend.app.rag.rag_pipeline import RAGPipeline


def main():

    rag = RAGPipeline()

    print("\n========== ENTERPRISE RAG CHAT ==========")

    while True:

        question = input("\nAsk a question (type exit to stop): ")

        if question.strip().lower() == "exit":
            break

        if not question.strip():
            continue

        try:
            result = rag.answer_question(
                question=question,
                top_k=5
            )

            print("\n========== GENERATED ANSWER ==========")
            print(result["answer"])

            print("\n========== SOURCES ==========")

            for source in result["sources"]:

                print(
                    f"\n{source['source']}: "
                    f"{source['filename']}"
                )

                print("Page:", source["page_numbers"])

                print(
                    "Similarity:",
                    round(source["similarity_score"], 4)
                )

        except Exception as error:
            print("\nRAG execution failed:", error)


if __name__ == "__main__":
    main()