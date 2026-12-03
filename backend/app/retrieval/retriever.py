
import math
import time


class SemanticRetriever:

    def __init__(self, embedding_service, vector_store):

        self.embedding_service = embedding_service
        self.vector_store = vector_store

        print("Semantic Retriever initialized")

    def _normalize_document_ids(self, document_ids):
        """
        Normalize document IDs:
        - Accept a single ID or a list of IDs.
        - Remove empty values.
        - Remove duplicates.
        """

        if document_ids is None:
            return None

        if isinstance(document_ids, str):
            document_ids = [document_ids]

        normalized_ids = []

        for document_id in document_ids:

            if not isinstance(document_id, str):
                continue

            document_id = document_id.strip()

            if document_id and document_id not in normalized_ids:
                normalized_ids.append(document_id)

        return normalized_ids

    def _build_document_filter(self, document_ids):
        """
        Build ChromaDB metadata filter.
        """

        if document_ids is None:
            return None

        if len(document_ids) == 1:
            return {
                "document_id": document_ids[0]
            }

        return {
            "document_id": {
                "$in": document_ids
            }
        }

    def _validate_query_embedding(self, query_embedding):
        """
        Validate the generated query embedding.
        """

        if query_embedding is None:
            raise ValueError(
                "Query embedding generation returned None"
            )

        if len(query_embedding) == 0:
            raise ValueError(
                "Query embedding is empty"
            )

        if not all(
            math.isfinite(float(value))
            for value in query_embedding
        ):
            raise ValueError(
                "Query embedding contains invalid values"
            )

        return query_embedding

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

        if not isinstance(question, str) or not question.strip():
            raise ValueError("Question cannot be empty")

        if not isinstance(top_k, int) or isinstance(top_k, bool) or top_k < 1:
            raise ValueError("top_k must be a positive integer")

        start_time = time.perf_counter()

        print("\n[RETRIEVER] Starting retrieval")

        # --------------------------------------------------
        # STEP 1: NORMALIZE DOCUMENT IDS
        # --------------------------------------------------

        document_ids = self._normalize_document_ids(document_ids)

        if document_ids is not None and not document_ids:

            print("[RETRIEVER] No valid document IDs supplied")

            return []

        # --------------------------------------------------
        # STEP 2: BUILD DOCUMENT FILTER
        # --------------------------------------------------

        where = self._build_document_filter(document_ids)

        if document_ids is not None:

            print(
                f"[RETRIEVER] Searching within "
                f"{len(document_ids)} selected documents"
            )

        else:

            print("[RETRIEVER] Searching all indexed documents")

        # --------------------------------------------------
        # STEP 3: GENERATE QUERY EMBEDDING
        # --------------------------------------------------

        embedding_start = time.perf_counter()

        print("[RETRIEVER] Generating query embedding...")

        query_embedding = (
            self.embedding_service.generate_query_embedding(
                question.strip()
            )
        )

        query_embedding = self._validate_query_embedding(
            query_embedding
        )

        embedding_time = time.perf_counter() - embedding_start

        # --------------------------------------------------
        # STEP 4: SEARCH CHROMADB
        # --------------------------------------------------

        search_start = time.perf_counter()

        print("[RETRIEVER] Searching ChromaDB...")

        search_args = {
            "query_embedding": query_embedding,
            "top_k": top_k
        }

        # Only pass the filter when one is required.
        if where is not None:
            search_args["where"] = where

        results = self.vector_store.search(**search_args)

        search_time = time.perf_counter() - search_start

        if not results:

            print("[RETRIEVER] No results returned")

            return []

        # --------------------------------------------------
        # STEP 5: EXTRACT CHROMADB RESULTS
        # --------------------------------------------------

        all_documents = results.get("documents")
        all_metadatas = results.get("metadatas")
        all_distances = results.get("distances")
        all_ids = results.get("ids")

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
        # STEP 6: TRANSFORM RESULTS
        # --------------------------------------------------

        retrieved_chunks = []

        for index, document in enumerate(documents):

            if not isinstance(document, str) or not document.strip():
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

            if distance is not None:

                distance = float(distance)

                if not math.isfinite(distance):
                    continue

                # ChromaDB cosine distance:
                # similarity = 1 - distance
                similarity_score = 1.0 - distance

            else:

                similarity_score = None

            retrieved_chunks.append({

                "chunk_id": chunk_id,

                "text": document,

                "metadata": metadata,

                "distance": distance,

                "similarity_score": similarity_score

            })

        # --------------------------------------------------
        # STEP 7: VALIDATE DOCUMENT SCOPE
        # --------------------------------------------------

        if document_ids is not None:

            selected_ids = set(document_ids)

            retrieved_chunks = [
                chunk
                for chunk in retrieved_chunks
                if chunk["metadata"].get("document_id")
                in selected_ids
            ]

        # --------------------------------------------------
        # STEP 8: LOG RETRIEVAL DETAILS
        # --------------------------------------------------

        total_time = time.perf_counter() - start_time

        print(
            f"[RETRIEVER] Successfully retrieved "
            f"{len(retrieved_chunks)} chunks"
        )

        print(
            f"[RETRIEVER] Embedding time: "
            f"{embedding_time:.3f}s"
        )

        print(
            f"[RETRIEVER] ChromaDB search time: "
            f"{search_time:.3f}s"
        )

        print(
            f"[RETRIEVER] Total retrieval time: "
            f"{total_time:.3f}s"
        )

        return retrieved_chunks
