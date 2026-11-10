# Enterprise Document Intelligence – RAG Platform

An AI-powered document intelligence application built using **Retrieval-Augmented Generation (RAG)**. It allows users to upload enterprise documents, extract information using document parsing and OCR, store semantic embeddings in a vector database, and ask natural-language questions to receive context-aware answers powered by Google Gemini.

## Overview

The application follows a modular monolithic architecture with a separate frontend and backend.

It combines document processing, OCR, structure-aware chunking, local embeddings, vector similarity search and LLM-based answer generation.

### Key Features

- Multi-format document ingestion.
- Document parsing using Docling.
- OCR support for image-based documents.
- Table structure extraction.
- Structure-aware chunking using Docling HybridChunker.
- Local text embeddings using Sentence Transformers.
- Persistent vector storage using ChromaDB.
- Semantic search using cosine distance.
- Metadata-based document filtering.
- Context-grounded answer generation using Gemini.
- Source metadata including document name, page information and similarity scores.
- REST API backend using FastAPI.
- Interactive frontend using Streamlit.

## Architecture

```text
                 USER
                   |
                   v
           STREAMLIT FRONTEND
                   |
             REST API Calls
                   |
                   v
             FASTAPI BACKEND
                   |
          +--------+---------+
          |                  |
          v                  v
    DOCUMENT UPLOAD       CHAT API
          |                  |
          v                  v
     DOCLING PARSER     QUERY EMBEDDING
          |                  |
     OCR + TABLE              v
     EXTRACTION          CHROMADB SEARCH
          |                  |
          v                  v
    HYBRID CHUNKER      RELEVANT CHUNKS
          |                  |
          v                  v
    MINI LM EMBEDDINGS   PROMPT BUILDER
          |                  |
          v                  v
       CHROMADB          GEMINI API
                             |
                             v
                      GENERATED ANSWER
                             |
                             v
                      SOURCE METADATA
                             |
                             v
                       STREAMLIT UI
```

### Document Ingestion Flow

1. User uploads a document through the Streamlit interface.
2. FastAPI receives and validates the uploaded file.
3. Docling extracts document content and structure.
4. OCR processes image-based content where configured.
5. Table extraction identifies structured table content.
6. HybridChunker divides the document into context-aware chunks.
7. Sentence Transformers generates embeddings for the chunks.
8. ChromaDB stores the chunks, embeddings and metadata.

### Question Answering Flow

1. User submits a natural-language question.
2. FastAPI validates the question and selected document IDs.
3. Sentence Transformers generates the query embedding.
4. ChromaDB retrieves the most relevant chunks using cosine-distance-based semantic search.
5. Metadata filtering restricts retrieval to selected documents.
6. The RAG pipeline builds a prompt using the retrieved context.
7. Gemini generates a response grounded in the supplied context.
8. The API returns the answer and source metadata.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Backend Framework | FastAPI |
| Frontend Framework | Streamlit |
| Document Processing | Docling |
| OCR and Table Extraction | Docling |
| Chunking Strategy | Docling HybridChunker |
| Embedding Framework | Sentence Transformers |
| Embedding Model | all-MiniLM-L6-v2 |
| Embedding Dimensions | 384 |
| Vector Database | ChromaDB |
| Similarity Metric | Cosine Distance |
| Retrieval Strategy | Dense Semantic Vector Search |
| Generative AI | Google Gemini API |
| Configuration | python-dotenv |
| API Documentation | FastAPI / Swagger UI |

## Project Structure

```text
rag_platform/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   │
│   │   ├── api/
│   │   │   ├── upload.py
│   │   │   ├── chat.py
│   │   │   └── documents.py
│   │   │
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── logger.py
│   │   │   └── services.py
│   │   │
│   │   ├── ingestion/
│   │   │   ├── parser.py
│   │   │   ├── ocr.py
│   │   │   ├── cleaner.py
│   │   │   ├── chunker.py
│   │   │   ├── normalizer.py
│   │   │   ├── processor.py
│   │   │   └── metadata.py
│   │   │
│   │   ├── embeddings/
│   │   │   └── embedding_service.py
│   │   │
│   │   ├── vectorstore/
│   │   │   └── chroma_store.py
│   │   │
│   │   ├── retrieval/
│   │   │   ├── retriever.py
│   │   │   └── reranker.py
│   │   │
│   │   ├── llm/
│   │   │   ├── gemini_client.py
│   │   │   └── prompt_template.py
│   │   │
│   │   ├── rag/
│   │   │   └── rag_pipeline.py
│   │   │
│   │   └── schemas/
│   │       ├── document.py
│   │       └── chat.py
│   │
│   └── requirements.txt
│
├── frontend/
│   └── streamlit_app.py
│
├── data/
│   ├── uploads/
│   └── processed/
│
├── chroma_db/
│
├── tests/
│
├── .env
├── .env.example
├── .gitignore
└── README.md
```

*Note: `chroma_db/`, uploaded documents and processed files are generated locally and are excluded from Git.*

## Prerequisites

Install the following before running the application:

- Python 3.10+ (use a version compatible with the installed Docling dependencies).
- Git.
- Google Gemini API key.
- Internet connection for initial Python package and embedding model downloads.

## Installation and Setup

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>

cd rag_platform
```

### 2. Create a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv

.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip

pip install -r backend/requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root.

Copy the contents of `.env.example` and provide your Gemini API key.

```env
GEMINI_API_KEY=your_actual_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

Never commit your actual `.env` file or API key.

## Running the Application

Run the backend and frontend in separate terminals.

### Terminal 1 – Start FastAPI Backend

From the project root:

```bash
uvicorn backend.app.main:app --reload
```

Backend URL:

```text
http://localhost:8000
```

Swagger API documentation:

```text
http://localhost:8000/docs
```

### Terminal 2 – Start Streamlit Frontend

From the project root:

```bash
streamlit run frontend/streamlit_app.py
```

Frontend URL:

```text
http://localhost:8501
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Backend health check |
| POST | `/documents/upload` | Upload and process documents |
| GET | `/documents` | Retrieve indexed documents |
| DELETE | `/documents/{document_id}` | Delete an indexed document |
| POST | `/chat` | Ask questions against selected documents |

## Retrieval Configuration

The application uses dense semantic retrieval.

- Embedding model: `sentence-transformers/all-MiniLM-L6-v2`
- Vector dimensions: 384
- Vector database: ChromaDB
- Distance metric: Cosine
- Default retrieval count: Top 5 chunks
- Document filtering: ChromaDB metadata filtering using document IDs

The application currently uses dense semantic search. BM25-based keyword search, hybrid retrieval and reranking are potential future enhancements.

## Cost and Deployment

Most components are open-source and can run locally.

| Component | Cost |
|---|---|
| Python | Free |
| FastAPI | Free |
| Streamlit | Free |
| Docling | Free |
| Sentence Transformers | Free |
| MiniLM model | Free model weights |
| ChromaDB | Free, open-source local deployment |
| Gemini API | Free tier and paid usage tiers |

Actual Gemini API charges depend on the selected model, token consumption and current pricing.

Local execution still requires system resources and storage.

## Security Considerations

- Store API keys in environment variables.
- Never commit `.env` files or credentials.
- Do not upload confidential enterprise documents to a public repository.
- Uploaded files and vector database data are excluded from Git.
- Production deployment should implement authentication, authorization, document-level access control and secure storage.

## Future Enhancements

Potential improvements:

- RAG evaluation and automated quality testing.
- Hybrid retrieval using BM25 and dense vector search.
- Cross-encoder reranking.
- Improved source traceability.
- User authentication and role-based access control.
- Background document processing.
- Docker-based deployment.
- Monitoring and observability.
- Improved handling of complex tables and scanned documents.

## Learning Outcomes

This project demonstrates practical implementation of:

- Retrieval-Augmented Generation.
- Document intelligence and OCR.
- Natural Language Processing.
- Text embeddings and vector representations.
- Vector databases.
- Semantic similarity search.
- LLM integration and prompt engineering.
- REST API development.
- Modular Python application architecture.
- Dependency injection and separation of concerns.

---

**Built with Python, Docling, Sentence Transformers, ChromaDB, FastAPI, Streamlit and Google Gemini.**