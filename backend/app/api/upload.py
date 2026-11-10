import os
import uuid

from pathlib import Path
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


@router.post("/upload")
def upload_document(file: UploadFile = File(...)):

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is required"
        )

    original_filename = Path(file.filename).name
    extension = Path(original_filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {extension}"
        )

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    unique_filename = f"{uuid.uuid4().hex}{extension}"
    file_path = UPLOAD_DIR / unique_filename

    try:
        # Save uploaded file
        with file_path.open("wb") as destination:
            while content := file.file.read(1024 * 1024):
                destination.write(content)

        services = get_services()

        # STEP 1: Parse document
        extracted = services["parser"].parse_document(
            str(file_path)
        )

        docling_document = extracted.get("docling_document")

        # Current processor expects a Docling document.
        # Plain-text ingestion will be added as a separate adapter.
        if docling_document is None:
            raise HTTPException(
                status_code=422,
                detail=(
                    "This file was parsed without a Docling document. "
                    "Plain-text ingestion needs a separate processing path."
                )
            )

        document_id = extracted["document_id"]

        # STEP 2: Chunk document
        processed = services["processor"].process_document(
            filename=original_filename,
            docling_document=docling_document,
            document_id=document_id
        )

        chunks = processed["chunks"]

        if not chunks:
            raise HTTPException(
                status_code=422,
                detail="No text chunks were generated from this document"
            )

        # STEP 3: Prepare embedding input
        embedding_texts = [
            chunk["embedding_text"]
            for chunk in chunks
        ]

        # STEP 4: Generate embeddings
        embeddings = services["embedding_service"].generate_embeddings(
            embedding_texts
        )

        # STEP 5: Prepare ChromaDB records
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

            # Preserve the original uploaded filename
            metadata["filename"] = original_filename

            metadatas.append(metadata)

        # STEP 6: Store in ChromaDB
        services["vector_store"].add_chunks(
            ids=chunk_ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas
        )

        return {
            "message": "Document uploaded and indexed successfully",
            "filename": original_filename,
            "document_id": document_id,
            "total_chunks": len(chunks),
            "status": "indexed"
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Document processing failed: {str(error)}"
        )

    finally:
        file.file.close()