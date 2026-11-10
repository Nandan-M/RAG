from fastapi import APIRouter, HTTPException

from backend.app.core.services import get_services


router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)


@router.get("")
def get_documents():

    try:
        services = get_services()

        documents = services["vector_store"].list_documents()

        return {
            "total_documents": len(documents),
            "documents": documents
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to retrieve documents: {str(error)}"
        )


@router.delete("/{document_id}")
def delete_document(document_id: str):

    try:
        services = get_services()

        vector_store = services["vector_store"]

        vector_store.delete_document(document_id)

        return {
            "message": "Document chunks deleted successfully",
            "document_id": document_id
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Document deletion failed: {str(error)}"
        )