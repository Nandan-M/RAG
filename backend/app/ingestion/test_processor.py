from backend.app.ingestion.parser import DocumentParser
from backend.app.ingestion.processor import DocumentProcessor


def main():

    parser = DocumentParser()

    # Step 1: Parse document
    extracted = parser.parse_document(
        "data/uploads/sample.pdf"
    )

    # Step 2: Chunk original DoclingDocument
    processor = DocumentProcessor()

    result = processor.process_document(
        filename=extracted["filename"],
        docling_document=extracted["docling_document"]
    )

    # Step 3: Inspect chunks
    print("\n========== CHUNKING SUMMARY ==========")

    print("Filename:", result["filename"])
    print("Total chunks:", result["total_chunks"])

    for chunk in result["chunks"]:

        print("\n------------------------------")

        print("Chunk:", chunk["chunk_index"])

        print("\nOriginal text:")
        print(chunk["text"][:500])

        print("\nContextualized text:")
        print(chunk["embedding_text"][:500])

        print("\nMetadata:")
        print(chunk["metadata"])


if __name__ == "__main__":
    main()