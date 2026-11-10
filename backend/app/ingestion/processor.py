import hashlib

from backend.app.ingestion.chunker import DocumentChunker


class DocumentProcessor:

    def __init__(self):

        self.chunker = DocumentChunker(
            embedding_model="sentence-transformers/all-MiniLM-L6-v2",
            max_tokens=180
        )

    def process_document(
        self,
        filename,
        docling_document,
        document_id
    ):

        chunks = self.chunker.chunk_document(
            docling_document
        )

        for chunk in chunks:

            index = chunk["chunk_index"]

            chunk_id = hashlib.sha256(
                f"{document_id}:{index}".encode("utf-8")
            ).hexdigest()

            chunk["metadata"]["document_id"] = document_id
            chunk["metadata"]["chunk_id"] = chunk_id

        return {
            "filename": filename,
            "document_id": document_id,
            "total_chunks": len(chunks),
            "chunks": chunks
        }