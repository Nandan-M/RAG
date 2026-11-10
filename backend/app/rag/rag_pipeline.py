
from backend.app.retrieval.retriever import SemanticRetriever
from backend.app.llm.gemini_client import GeminiClient
from backend.app.llm.prompt_template import (
    SYSTEM_PROMPT,
    USER_PROMPT_TEMPLATE
)


class RAGPipeline:

    def __init__(
        self,
        retriever=None,
        llm_client=None
    ):

        self.retriever = (
            retriever
            if retriever is not None
            else None
        )

        self.llm_client = (
            llm_client
            if llm_client is not None
            else GeminiClient()
        )

        print("RAG Pipeline initialized successfully")

    # ==================================================
    # MAIN RAG METHOD
    # ==================================================

    def answer_question(
        self,
        question,
        top_k=5,
        document_ids=None
    ):

        if not question or not question.strip():

            raise ValueError(
                "Question cannot be empty"
            )

        print("\n========== RAG PIPELINE STARTED ==========")

        # --------------------------------------------------
        # STEP 1: VALIDATE DOCUMENT SELECTION
        # --------------------------------------------------

        if document_ids is not None:

            document_ids = list(dict.fromkeys(
                document_id
                for document_id in document_ids
                if document_id and document_id.strip()
            ))

            if not document_ids:

                return {
                    "question": question,
                    "answer": (
                        "Please select at least one document "
                        "before asking a question."
                    ),
                    "sources": []
                }

        print("\n[STEP 1] Preparing document retrieval...")

        # --------------------------------------------------
        # STEP 2: RETRIEVE RELEVANT CHUNKS
        # --------------------------------------------------

        print("[STEP 2] Retrieving relevant chunks...")

        if self.retriever is None:

            raise RuntimeError(
                "SemanticRetriever was not injected. "
                "Initialize RAGPipeline with a retriever."
            )

        retrieved_chunks = self.retriever.retrieve(
            question=question,
            top_k=top_k,
            document_ids=document_ids
        )

        if retrieved_chunks is None:
            retrieved_chunks = []

        print(
            f"[SUCCESS] Retrieved {len(retrieved_chunks)} chunks"
        )

        # --------------------------------------------------
        # STEP 3: HANDLE EMPTY RETRIEVAL
        # --------------------------------------------------

        if not retrieved_chunks:

            print("[INFO] No relevant chunks found")

            return {
                "question": question,
                "answer": (
                    "I could not find sufficient information "
                    "in the selected documents to answer your question."
                ),
                "sources": []
            }

        # --------------------------------------------------
        # STEP 4: PREPARE CONTEXT
        # --------------------------------------------------

        print("\n[STEP 3] Preparing document context...")

        context_parts = []
        sources = []

        for index, chunk in enumerate(
            retrieved_chunks,
            start=1
        ):

            text = chunk.get("text") or ""

            if not text.strip():
                continue

            metadata = chunk.get("metadata") or {}

            filename = metadata.get(
                "filename",
                "Unknown document"
            )

            page_numbers = metadata.get(
                "page_numbers",
                "Not available"
            )

            similarity_score = chunk.get(
                "similarity_score"
            )

            source_label = f"Source {index}"

            context_parts.append(
                f"""
[{source_label}]
Filename: {filename}
Page: {page_numbers}

Content:
{text}
"""
            )

            sources.append({

                "source": source_label,

                "chunk_id": chunk.get("chunk_id"),

                "filename": filename,

                "page_numbers": page_numbers,

                "similarity_score": similarity_score,

                "text": text

            })

        if not context_parts:

            return {
                "question": question,
                "answer": (
                    "I could not find readable content "
                    "in the selected documents."
                ),
                "sources": []
            }

        context = "\n\n".join(context_parts)

        print("[SUCCESS] Context prepared")

        print(
            "Number of sources:",
            len(sources)
        )

        print(
            "Context length:",
            len(context),
            "characters"
        )

        # --------------------------------------------------
        # STEP 5: BUILD PROMPT
        # --------------------------------------------------

        print("\n[STEP 4] Building LLM prompt...")

        user_prompt = USER_PROMPT_TEMPLATE.format(
            context=context,
            question=question
        )

        print("[SUCCESS] Prompt created")

        print(
            "Prompt length:",
            len(user_prompt),
            "characters"
        )

        # --------------------------------------------------
        # STEP 6: CALL GEMINI
        # --------------------------------------------------

        print("\n[STEP 5] Sending request to Gemini...")

        answer = self.llm_client.generate_response(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=user_prompt,
            temperature=0.2,
            max_tokens=1024
        )

        if not answer or not answer.strip():

            raise ValueError(
                "LLM returned an empty answer"
            )

        print("[SUCCESS] Gemini response generated")

        # --------------------------------------------------
        # STEP 7: RETURN FINAL RESPONSE
        # --------------------------------------------------

        print("\n[STEP 6] Preparing final response...")

        result = {

            "question": question,

            "answer": answer,

            "sources": sources

        }

        print("========== RAG PIPELINE COMPLETED ==========\n")

        return result
