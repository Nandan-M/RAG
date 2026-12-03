
import uuid
import time
from pathlib import Path
from typing import List, Dict, Any

import numpy as np

from fastapi import APIRouter, UploadFile, File, HTTPException

from backend.app.core.services import get_services


router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)

UPLOAD_DIR = Path("./data/uploads")

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".docx",
    ".pptx",
    ".xlsx",
    ".csv",
    ".html",
    ".htm",
    ".md",
    ".png",
    ".jpg",
    ".jpeg",
    ".tiff",
    ".bmp",
    ".txt"
}

# Performance configuration
UPLOAD_READ_SIZE = 1024 * 1024       # 1 MB
EMBEDDING_BATCH_SIZE = 16
CHROMA_BATCH_SIZE = 100


def save_uploaded_file(file: UploadFile, file_path: Path) -> int:
    """
    Save the uploaded file in blocks.
    Returns the total file size in bytes.
    """

    total_bytes = 0

    with file_path.open("wb") as destination:

        while True:
            content = file.file.read(UPLOAD_READ_SIZE)

            if not content:
                break

            destination.write(content)
            total_bytes += len(content)

    if total_bytes == 0:
        raise ValueError("Uploaded file is empty")

    return total_bytes


def generate_embeddings_in_batches(
    embedding_service,
    embedding_texts: List[str]
):
    """
    Generate embeddings in smaller batches to control CPU memory usage.

    Returns one combined NumPy array in the original chunk order.
    """

    embedding_batches = []

    for start in range(0, len(embedding_texts), EMBEDDING_BATCH_SIZE):

        end = start + EMBEDDING_BATCH_SIZE

        batch_texts = embedding_texts[start:end]

        batch_embeddings = embedding_service.generate_embeddings(
            batch_texts,
            batch_size=EMBEDDING_BATCH_SIZE
        )

        batch_embeddings = np.asarray(
            batch_embeddings,
            dtype=np.float32
        )

        if len(batch_embeddings) != len(batch_texts):
            raise ValueError(
                f"Embedding count mismatch in batch {start}:{end}"
            )

        if not np.isfinite(batch_embeddings).all():
            raise ValueError(
                f"Invalid embedding values in batch {start}:{end}"
            )

        embedding_batches.append(batch_embeddings)

    if not embedding_batches:
        raise ValueError("No embeddings were generated")

    return np.concatenate(embedding_batches, axis=0)


def store_chunks_in_batches(
    vector_store,
    chunk_ids,
    documents,
    embeddings,
    metadatas
):
    """
    Store document chunks in smaller ChromaDB batches.
    """

    total_chunks = len(chunk_ids)

    for start in range(0, total_chunks, CHROMA_BATCH_SIZE):

        end = min(
            start + CHROMA_BATCH_SIZE,
            total_chunks
        )

        vector_store.add_chunks(
            ids=chunk_ids[start:end],
            documents=documents[start:end],
            embeddings=embeddings[start:end],
            metadatas=metadatas[start:end]
        )


def process_single_document(
    file: UploadFile,
    services: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Saves, parses, chunks, embeds and indexes one document.

    Each document is processed independently.
    """

    total_start = time.perf_counter()

    timings = {
        "upload_seconds": 0.0,
        "parsing_seconds": 0.0,
        "chunking_seconds": 0.0,
        "embedding_seconds": 0.0,
        "indexing_seconds": 0.0
    }

    original_filename = (
        Path(file.filename.replace("\\", "/")).name
        if file.filename else ""
    )

    if not original_filename:
        file.file.close()

        return {
            "filename": None,
            "status": "failed",
            "error": "Filename is required",
            "processing_times": timings
        }

    extension = Path(original_filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        file.file.close()

        return {
            "filename": original_filename,
            "status": "failed",
            "error": f"Unsupported file type: {extension}",
            "processing_times": timings
        }

    unique_filename = f"{uuid.uuid4().hex}{extension}"
    file_path = UPLOAD_DIR / unique_filename

    document_id = None
    total_chunks = 0

    try:

        # STEP 1: Save uploaded document

        stage_start = time.perf_counter()

        file_size = save_uploaded_file(
            file,
            file_path
        )

        timings["upload_seconds"] = (
            time.perf_counter() - stage_start
        )

        # STEP 2: Parse document

        stage_start = time.perf_counter()

        extracted = services["parser"].parse_document(
            str(file_path)
        )

        timings["parsing_seconds"] = (
            time.perf_counter() - stage_start
        )

        docling_document = extracted.get(
            "docling_document"
        )

        if docling_document is None:
            raise ValueError(
                "This file was parsed without a Docling document. "
                "Plain-text ingestion needs a separate processing path."
            )

        document_id = extracted.get("document_id")

        if not document_id:
            raise ValueError(
                "Parser did not return a document_id"
            )

        # STEP 3: Chunk document

        stage_start = time.perf_counter()

        processed = services["processor"].process_document(
            filename=original_filename,
            docling_document=docling_document,
            document_id=document_id
        )

        timings["chunking_seconds"] = (
            time.perf_counter() - stage_start
        )

        chunks = processed.get("chunks", [])

        if not chunks:
            raise ValueError(
                "No text chunks were generated from this document"
            )

        total_chunks = len(chunks)

        # STEP 4: Prepare embedding input

        embedding_texts = [
            chunk["embedding_text"]
            for chunk in chunks
        ]

        # STEP 5: Generate embeddings in batches

        stage_start = time.perf_counter()

        embeddings = generate_embeddings_in_batches(
            embedding_service=services["embedding_service"],
            embedding_texts=embedding_texts
        )

        timings["embedding_seconds"] = (
            time.perf_counter() - stage_start
        )

        if len(embeddings) != total_chunks:
            raise ValueError(
                "Number of generated embeddings does not match "
                "the number of document chunks"
            )

        # STEP 6: Prepare ChromaDB records

        chunk_ids = [
            chunk["metadata"]["chunk_id"]
            for chunk in chunks
        ]

        documents = [
            chunk["text"]
            for chunk in chunks
        ]

        metadatas = []

        for chunk in chunks:

            metadata = chunk["metadata"].copy()

            metadata["filename"] = original_filename

            metadatas.append(metadata)

        # STEP 7: Store chunks in ChromaDB batches

        stage_start = time.perf_counter()

        store_chunks_in_batches(
            vector_store=services["vector_store"],
            chunk_ids=chunk_ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas
        )

        timings["indexing_seconds"] = (
            time.perf_counter() - stage_start
        )

        total_seconds = time.perf_counter() - total_start

        print(
            f"\nDocument indexed: {original_filename}\n"
            f"File size: {file_size / (1024 * 1024):.2f} MB\n"
            f"Chunks: {total_chunks}\n"
            f"Upload: {timings['upload_seconds']:.2f}s\n"
            f"Parsing: {timings['parsing_seconds']:.2f}s\n"
            f"Chunking: {timings['chunking_seconds']:.2f}s\n"
            f"Embedding: {timings['embedding_seconds']:.2f}s\n"
            f"Indexing: {timings['indexing_seconds']:.2f}s\n"
            f"Total: {total_seconds:.2f}s\n"
        )

        return {
            "filename": original_filename,
            "document_id": document_id,
            "total_chunks": total_chunks,
            "file_size_mb": round(
                file_size / (1024 * 1024), 2
            ),
            "status": "indexed",
            "processing_times": {
                **{
                    key: round(value, 2)
                    for key, value in timings.items()
                },
                "total_seconds": round(total_seconds, 2)
            }
        }

    except Exception as error:

        total_seconds = time.perf_counter() - total_start

        print(
            f"Document processing failed: {original_filename}: {error}"
        )

        return {
            "filename": original_filename,
            "document_id": document_id,
            "total_chunks": total_chunks,
            "status": "failed",
            "error": str(error),
            "processing_times": {
                **{
                    key: round(value, 2)
                    for key, value in timings.items()
                },
                "total_seconds": round(total_seconds, 2)
            }
        }

    finally:
        file.file.close()


@router.post("/upload")
def upload_documents(
    files: List[UploadFile] = File(...)
):
    """
    Upload and index multiple documents.

    Services are initialized once per request.
    Files are processed sequentially to control CPU and RAM usage.
    """

    if not files:
        raise HTTPException(
            status_code=400,
            detail="Please upload at least one document"
        )

    UPLOAD_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    results = []

    try:

        # Initialize services once for the batch

        services = get_services()

    except Exception as error:

        for file in files:
            file.file.close()

        raise HTTPException(
            status_code=500,
            detail=(
                "Unable to initialize ingestion services: "
                f"{str(error)}"
            )
        )

    batch_start = time.perf_counter()

    # Process documents independently and sequentially

    for file in files:

        result = process_single_document(
            file=file,
            services=services
        )

        results.append(result)

    batch_seconds = time.perf_counter() - batch_start

    total_files = len(results)

    successful_files = sum(
        1 for result in results
        if result["status"] == "indexed"
    )

    failed_files = total_files - successful_files

    if failed_files == 0:
        overall_status = "completed"

    elif successful_files == 0:
        overall_status = "failed"

    else:
        overall_status = "partially_completed"

    return {
        "message": "Document batch processing completed",
        "overall_status": overall_status,
        "total_files": total_files,
        "successful_files": successful_files,
        "failed_files": failed_files,
        "total_processing_seconds": round(
            batch_seconds, 2
        ),
        "results": results
    }
