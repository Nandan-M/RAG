from docling.chunking import HybridChunker
from docling_core.transforms.chunker.tokenizer.huggingface import (
    HuggingFaceTokenizer
)
from transformers import AutoTokenizer


class DocumentChunker:

    def __init__(
        self,
        embedding_model="sentence-transformers/all-MiniLM-L6-v2",
        max_tokens=200
    ):

        self.embedding_model = embedding_model

        # Load tokenizer matching our embedding model
        hf_tokenizer = AutoTokenizer.from_pretrained(
            embedding_model
        )

        # Configure Docling tokenizer
        tokenizer = HuggingFaceTokenizer(
            tokenizer=hf_tokenizer,
            max_tokens=max_tokens
        )

        # Initialize Docling HybridChunker
        self.chunker = HybridChunker(
            tokenizer=tokenizer,
            merge_peers=True
        )

    def chunk_document(self, docling_document):

        chunks = self.chunker.chunk(
            dl_doc=docling_document
        )

        processed_chunks = []

        for index, chunk in enumerate(chunks):

            contextualized_text = self.chunker.contextualize(
                chunk=chunk
        )

            raw_metadata = chunk.meta.export_json_dict()

            # Extract page numbers
            page_numbers = sorted({
                item_prov["page_no"]
                for item in raw_metadata.get("doc_items", [])
                for item_prov in item.get("prov", [])
                if item_prov.get("page_no") is not None
            })

            # Extract heading hierarchy
            headings = raw_metadata.get("headings", [])

            origin = raw_metadata.get("origin", {})

            # Chroma-compatible metadata
            chroma_metadata = {
                "filename": origin.get("filename", ""),
                "page_numbers": ",".join(map(str, page_numbers)),
                "headings": " > ".join(headings),
                "chunk_index": index,
                "mimetype": origin.get("mimetype", "")
            }

            processed_chunks.append({
                "chunk_index": index,
                "text": chunk.text,
                "embedding_text": contextualized_text,
                "metadata": chroma_metadata,
                "full_metadata": raw_metadata
            })

        return processed_chunks    