from backend.app.ingestion.parser import DocumentParser
from backend.app.ingestion.processor import DocumentProcessor

from backend.app.embeddings.embedding_service import EmbeddingService

from backend.app.vectorstore.chroma_store import ChromaStore

from backend.app.retrieval.retriever import SemanticRetriever


def main():

    # =================================
    # STEP 1: PARSE DOCUMENT
    # =================================

    parser = DocumentParser()

    extracted = parser.parse_document(
        "data/uploads/sample.pdf"
    )

    # =================================
    # STEP 2: CHUNK DOCUMENT
    # =================================

    processor = DocumentProcessor()

    processed = processor.process_document(
        filename=extracted["filename"],
        docling_document=extracted["docling_document"],
        document_id=extracted["document_id"]
    )

    chunks = processed["chunks"]

    print("\nTotal chunks:", len(chunks))

    if not chunks:
        print("No chunks generated.")
        return

    # =================================
    # STEP 3: GENERATE EMBEDDINGS
    # =================================

    embedding_service = EmbeddingService()

    texts = [
        chunk["embedding_text"]
        for chunk in chunks
    ]

    embeddings = embedding_service.generate_embeddings(
        texts
    )

    print("\nEmbedding shape:", embeddings.shape)

    # =================================
    # STEP 4: STORE IN CHROMADB
    # =================================

    vector_store = ChromaStore()

    ids = [
        chunk["metadata"]["chunk_id"]
        for chunk in chunks
    ]

    documents = texts

    metadatas = [
        chunk["metadata"]
        for chunk in chunks
    ]

    vector_store.add_chunks(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )

    print(
        "\nTotal vectors in database:",
        vector_store.get_collection_count()
    )

    # =================================
    # STEP 5: SEMANTIC SEARCH
    # =================================

    retriever = SemanticRetriever(
        embedding_service=embedding_service,
        vector_store=vector_store
    )

    while True:

        question = input(
            "\nAsk a question (type exit to stop): "
        )

        if question.lower() == "exit":
            break

        results = retriever.retrieve(
            question=question,
            top_k=5
        )

        print("\n========== SEARCH RESULTS ==========")

        for index, result in enumerate(results, 1):

            print(f"\nResult {index}")

            print("Similarity:", round(
                result["similarity_score"], 4
            ))

            print(
                "Source:",
                result["metadata"]["filename"]
            )

            print(
                "Page:",
                result["metadata"]["page_numbers"]
            )

            print("\nContent:")
            print(result["text"][:1000])


if __name__ == "__main__":
    main()