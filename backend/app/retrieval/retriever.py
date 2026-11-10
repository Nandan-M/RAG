
class SemanticRetriever:

    def __init__(self, embedding_service, vector_store):

        self.embedding_service = embedding_service
        self.vector_store = vector_store

        print("Semantic Retriever initialized")

    def retrieve(
        self,
        question,
        top_k=5,
        document_ids=None
    ):
        """
        Retrieve relevant chunks from ChromaDB.

        Args:
            question: User's question.
            top_k: Maximum number of chunks to retrieve.
            document_ids: Optional list of document IDs.
                          If supplied, search only those documents.

        Returns:
            List of retrieved chunks with text, metadata,
            distance and similarity score.
        """

        if not question or not question.strip():
            raise ValueError("Question cannot be empty")

        if top_k < 1:
            raise ValueError("top_k must be greater than zero")

        print("\n[RETRIEVER] Starting retrieval")

        # --------------------------------------------------
        # STEP 1: GENERATE QUERY EMBEDDING
        # --------------------------------------------------

        print("[RETRIEVER] Generating query embedding...")

        query_embedding = (
            self.embedding_service.generate_query_embedding(
                question
            )
        )

        if query_embedding is None:
            raise ValueError("Query embedding generation returned None")

        # --------------------------------------------------
        # STEP 2: BUILD DOCUMENT FILTER
        # --------------------------------------------------

        where = None

        if document_ids is not None:

            # Remove empty values and duplicates
            document_ids = list(dict.fromkeys(
                document_id
                for document_id in document_ids
                if document_id and document_id.strip()
            ))

            if not document_ids:
                print("[RETRIEVER] No document IDs supplied")
                return []

            if len(document_ids) == 1:

                where = {
                    "document_id": document_ids[0]
                }

            else:

                where = {
                    "document_id": {
                        "$in": document_ids
                    }
                }

            print(
                f"[RETRIEVER] Searching within "
                f"{len(document_ids)} selected documents"
            )

        else:

            print("[RETRIEVER] Searching all indexed documents")

        # --------------------------------------------------
        # STEP 3: SEARCH CHROMADB
        # --------------------------------------------------

        print("[RETRIEVER] Searching ChromaDB...")

        results = self.vector_store.search(
            query_embedding=query_embedding,
            top_k=top_k,
            where=where
        )

        if not results:
            print("[RETRIEVER] No results returned")
            return []

        # --------------------------------------------------
        # STEP 4: EXTRACT CHROMADB RESULTS
        # --------------------------------------------------

        all_documents = results.get("documents") or []
        all_metadatas = results.get("metadatas") or []
        all_distances = results.get("distances") or []
        all_ids = results.get("ids") or []

        if not all_documents or not all_documents[0]:

            print("[RETRIEVER] No matching chunks found")

            return []

        documents = all_documents[0]

        metadatas = (
            all_metadatas[0]
            if all_metadatas and all_metadatas[0]
            else []
        )

        distances = (
            all_distances[0]
            if all_distances and all_distances[0]
            else []
        )

        chunk_ids = (
            all_ids[0]
            if all_ids and all_ids[0]
            else []
        )

        # --------------------------------------------------
        # STEP 5: TRANSFORM RESULTS
        # --------------------------------------------------

        retrieved_chunks = []

        for index, document in enumerate(documents):

            if not document:
                continue

            metadata = (
                metadatas[index]
                if index < len(metadatas)
                and metadatas[index] is not None
                else {}
            )

            distance = (
                distances[index]
                if index < len(distances)
                else None
            )

            chunk_id = (
                chunk_ids[index]
                if index < len(chunk_ids)
                else metadata.get("chunk_id")
            )

            # ChromaDB cosine distance:
            # similarity = 1 - distance
            similarity_score = (
                1.0 - float(distance)
                if distance is not None
                else None
            )

            retrieved_chunks.append({

                "chunk_id": chunk_id,

                "text": document,

                "metadata": metadata,

                "distance": (
                    float(distance)
                    if distance is not None
                    else None
                ),

                "similarity_score": similarity_score

            })

        # --------------------------------------------------
        # STEP 6: VALIDATE DOCUMENT SCOPE
        # --------------------------------------------------

        if document_ids is not None:

            selected_ids = set(document_ids)

            retrieved_chunks = [
                chunk
                for chunk in retrieved_chunks
                if chunk["metadata"].get("document_id")
                in selected_ids
            ]

        print(
            f"[RETRIEVER] Successfully retrieved "
            f"{len(retrieved_chunks)} chunks"
        )

        return retrieved_chunks
