from fastapi import FastAPI

from backend.app.api.upload import router as upload_router
from backend.app.api.chat import router as chat_router
from backend.app.api.documents import router as documents_router


app = FastAPI(
    title="Enterprise RAG Platform",
    description="Document intelligence and retrieval-augmented generation API",
    version="1.0.0"
)


# Register API routes
app.include_router(upload_router)
app.include_router(chat_router)
app.include_router(documents_router)


@app.get("/health", tags=["Health"])
def health_check():

    return {
        "status": "healthy",
        "application": "Enterprise RAG Platform"
    }


@app.get("/", tags=["Root"])
def root():

    return {
        "message": "Welcome to Enterprise RAG Platform",
        "docs": "/docs"
    }