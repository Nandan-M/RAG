
import chromadb
import numpy as np


class ChromaStore:

    def __init__(
        self,
        persist_directory="./chroma_db",
        collection_name="rag_chunks_v1"
    ):

        self.client = chromadb.PersistentClient(
            path=persist_directory
        )

        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            configuration={
                "hnsw": {
                    "space": "cosine"
                }
            }
        )

        print("ChromaDB initialized!")
        print("Collection:", collection_name)
        print("Existing chunks:", self.collection.count())

    def add_chunks(
        self,
        ids,
        documents,
        embeddings,
        metadatas
    ):

        if not ids:
            return

        total = len(ids)

        if not (
            len(documents) == total
            and len(metadatas) == total
            and len(embeddings) == total
        ):
            raise ValueError(
                "IDs, documents, embeddings and metadata "
                "must have the same number of records"
            )

        embeddings = np.asarray(
            embeddings,
            dtype=np.float32
        )

        if embeddings.ndim != 2:
            raise ValueError(
                "Embeddings must be a two-dimensional array"
            )

        if not np.isfinite(embeddings).all():
            raise ValueError(
                "Embeddings contain invalid numerical values"
            )

        self.collection.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings.tolist(),
            metadatas=metadatas
        )

        print(f"Stored {total} chunks in ChromaDB")

    def search(
        self,
        query_embedding,
        top_k=5,
        where=None
    ):

        collection_count = self.collection.count()

        if collection_count == 0:
            return {
                "ids": [[]],
                "documents": [[]],
                "metadatas": [[]],
                "distances": [[]]
            }

        results = self.collection.query(
            query_embeddings=[
                np.asarray(
                    query_embedding,
                    dtype=np.float32
                ).tolist()
            ],
            n_results=min(top_k, collection_count),
            where=where,
            include=[
                "documents",
                "metadatas",
                "distances"
            ]
        )

        return results

    def get_collection_count(self):

        return self.collection.count()

    def delete_document(self, document_id):

        self.collection.delete(
            where={
                "document_id": document_id
            }
        )

        print(f"Deleted document: {document_id}")

    def list_documents(self):

        results = self.collection.get(
            include=["metadatas"]
        )

        documents = {}

        metadatas = results.get("metadatas") or []

        for metadata in metadatas:

            document_id = metadata.get("document_id")

            if not document_id:
                continue

            if document_id not in documents:
                documents[document_id] = {
                    "document_id": document_id,
                    "filename": metadata.get(
                        "filename",
                        "Unknown"
                    ),
                    "total_chunks": 0
                }

            documents[document_id]["total_chunks"] += 1

        return list(documents.values())
