from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.app.core.services import get_services


router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)


class ChatRequest(BaseModel):

    question: str = Field(
        ...,
        min_length=1
    )

    top_k: int = Field(
        default=5,
        ge=1,
        le=20
    )

    document_ids: list[str] = Field(
        ...,
        min_length=1
    )


@router.post("")
def chat(request: ChatRequest):

    try:
        services = get_services()

        # Validate selected documents against indexed documents
        available_documents = (
            services["vector_store"].list_documents()
        )

        available_ids = {
            document["document_id"]
            for document in available_documents
        }

        invalid_ids = (
            set(request.document_ids) - available_ids
        )

        if invalid_ids:
            raise HTTPException(
                status_code=404,
                detail="One or more selected documents are not indexed."
            )

        result = services["rag_pipeline"].answer_question(
            question=request.question,
            top_k=request.top_k,
            document_ids=request.document_ids
        )

        return {
            "question": result["question"],
            "answer": result["answer"],
            "sources": result["sources"]
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Chat execution failed: {str(error)}"
        )