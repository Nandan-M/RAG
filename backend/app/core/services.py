from functools import lru_cache

from backend.app.ingestion.parser import DocumentParser
from backend.app.ingestion.processor import DocumentProcessor
from backend.app.embeddings.embedding_service import EmbeddingService
from backend.app.vectorstore.chroma_store import ChromaStore
from backend.app.retrieval.retriever import SemanticRetriever
from backend.app.llm.gemini_client import GeminiClient
from backend.app.rag.rag_pipeline import RAGPipeline


@lru_cache(maxsize=1)
def get_services():
    """
    Create shared application services.
    These instances are reused across API requests.
    """

    parser = DocumentParser()
    processor = DocumentProcessor()

    embedding_service = EmbeddingService()

    vector_store = ChromaStore(
        persist_directory="./chroma_db",
        collection_name="rag_chunks_v1"
    )

    retriever = SemanticRetriever(
        embedding_service=embedding_service,
        vector_store=vector_store
    )

    llm_client = GeminiClient()

    rag_pipeline = RAGPipeline(
        retriever=retriever,
        llm_client=llm_client
    )

    return {
        "parser": parser,
        "processor": processor,
        "embedding_service": embedding_service,
        "vector_store": vector_store,
        "retriever": retriever,
        "llm_client": llm_client,
        "rag_pipeline": rag_pipeline
    }