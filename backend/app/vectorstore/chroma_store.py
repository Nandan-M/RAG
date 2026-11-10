import chromadb


class ChromaStore:

    def __init__(
        self,
        persist_directory="./chroma_db",
        collection_name="rag_chunks_v1"
    ):

        # Initialize persistent ChromaDB client
        self.client = chromadb.PersistentClient(
            path=persist_directory
        )

        # Create or retrieve collection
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

    def add_chunks(
        self,
        ids,
        documents,
        embeddings,
        metadatas
    ):

        if not ids:
            return

        # Insert or update records
        self.collection.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings.tolist(),
            metadatas=metadatas
        )

        print(f"Stored {len(ids)} chunks in ChromaDB")

    def search(
        self,
        query_embedding,
        top_k=5,
        where=None
    ):

        results = self.collection.query(
            query_embeddings=[
                query_embedding.tolist()
            ],
            n_results=top_k,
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
                    "filename": metadata.get("filename", "Unknown"),
                    "total_chunks": 0
                }

            documents[document_id]["total_chunks"] += 1

        return list(documents.values())