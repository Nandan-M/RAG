
import re
from typing import Any, Dict, List, Optional

from backend.app.retrieval.retriever import SemanticRetriever
from backend.app.llm.gemini_client import GeminiClient

from backend.app.llm.prompt_template import (
    SYSTEM_PROMPT,
    USER_PROMPT_TEMPLATE
)


class RAGPipeline:
    """
    Main RAG orchestration pipeline.

    Workflow:
        User Question
            |
        Split Multiple Questions
            |
        SemanticRetriever
            |
        Retrieve Relevant Chunks
            |
        Build Document Context
            |
        Gemini LLM
            |
        Generate Individual Answers
            |
        Combine Answers and Sources
    """

    def __init__(
        self,
        retriever=None,
        llm_client=None,
        default_top_k=5,
        temperature=0.2,
        max_output_tokens=2048
    ):
        self.retriever = retriever

        self.llm_client = (
            llm_client
            if llm_client is not None
            else GeminiClient()
        )

        self.default_top_k = default_top_k
        self.temperature = temperature
        self.max_output_tokens = max_output_tokens

        print("[RAG] RAG Pipeline initialized successfully.")

    # ==================================================
    # 1. SPLIT MULTIPLE QUESTIONS
    # ==================================================

    @staticmethod
    def split_questions(user_input: str) -> List[str]:
        """
        Split multiple questions from user input.

        Supported formats:

        1. What is RAG?
        2. What are embeddings?

        1. What is RAG? 2. What are embeddings?

        Q1: What is RAG?
        Q2: What are embeddings?

        What is RAG? What are embeddings?

        Also supports bullet-point questions.
        """

        if not user_input or not user_input.strip():
            return []

        questions = []

        lines = [
            line.strip()
            for line in user_input.splitlines()
            if line.strip()
        ]

        for line in lines:

            # Remove leading numbering or Q1 labels.
            line = re.sub(
                r"^(?:\d{1,2}[\.\)]\s*|Q\d+\s*[:.)]\s*)",
                "",
                line,
                flags=re.IGNORECASE
            )

            # Remove leading bullet characters.
            line = re.sub(r"^[-*•]\s*", "", line)

            # Split inline numbered questions.
            numbered_parts = re.split(
                r"\s+(?=(?:\d{1,2}[\.\)]|Q\d+\s*[:.)])\s*)",
                line,
                flags=re.IGNORECASE
            )

            for numbered_part in numbered_parts:

                part = numbered_part.strip()

                # Remove numbering from each extracted part.
                part = re.sub(
                    r"^(?:\d{1,2}[\.\)]\s*|Q\d+\s*[:.)]\s*)",
                    "",
                    part,
                    flags=re.IGNORECASE
                )

                part = re.sub(r"^[-*•]\s*", "", part)

                # Split sentences ending with question marks.
                question_parts = re.split(
                    r"(?<=\?)\s+",
                    part
                )

                for question in question_parts:

                    question = question.strip()

                    if question:
                        questions.append(question)

        # Remove duplicate questions while preserving order.
        unique_questions = []
        seen = set()

        for question in questions:

            normalized = question.casefold()

            if normalized not in seen:
                seen.add(normalized)
                unique_questions.append(question)

        return unique_questions

    # ==================================================
    # 2. VALIDATE SELECTED DOCUMENTS
    # ==================================================

    @staticmethod
    def _normalize_document_ids(
        document_ids: Optional[List[str]]
    ) -> Optional[List[str]]:

        if document_ids is None:
            return None

        return list(
            dict.fromkeys(
                document_id.strip()
                for document_id in document_ids
                if isinstance(document_id, str)
                and document_id.strip()
            )
        )

    # ==================================================
    # 3. BUILD CONTEXT FROM RETRIEVED CHUNKS
    # ==================================================

    @staticmethod
    def _build_context(
        retrieved_chunks: List[Dict[str, Any]]
    ):

        context_parts = []
        sources = []

        for index, chunk in enumerate(
            retrieved_chunks,
            start=1
        ):

            chunk_text = chunk.get("text") or ""

            if not chunk_text.strip():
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

            source_label = f"Source {index}"

            context_parts.append(
                f"""
[{source_label}]

Filename: {filename}
Page: {page_numbers}

Content:
{chunk_text}
"""
            )

            sources.append({
                "source": source_label,
                "chunk_id": chunk.get("chunk_id"),
                "filename": filename,
                "page_numbers": page_numbers,
                "similarity_score": chunk.get(
                    "similarity_score"
                ),
                "text": chunk_text
            })

        context = "\n\n".join(context_parts)

        return context, sources

    # ==================================================
    # 4. ANSWER ONE QUESTION
    # ==================================================

    def _answer_single_question(
        self,
        question: str,
        top_k: int,
        document_ids: Optional[List[str]]
    ) -> Dict[str, Any]:

        print(f"\n[RAG] Retrieving context for: {question}")

        # ----------------------------------------------
        # Retrieve relevant chunks
        # ----------------------------------------------

        retrieved_chunks = self.retriever.retrieve(
            question=question,
            top_k=top_k,
            document_ids=document_ids
        ) or []

        if not retrieved_chunks:

            return {
                "question": question,
                "answer": (
                    "I could not find sufficient information "
                    "in the selected documents to answer this question."
                ),
                "sources": []
            }

        # ----------------------------------------------
        # Build context
        # ----------------------------------------------

        context, sources = self._build_context(
            retrieved_chunks
        )

        if not context.strip():

            return {
                "question": question,
                "answer": (
                    "No readable information was found "
                    "in the selected documents."
                ),
                "sources": []
            }

        print(
            f"[RAG] Context prepared using "
            f"{len(sources)} chunk(s)."
        )

        # ----------------------------------------------
        # Build Gemini prompt
        # ----------------------------------------------

        user_prompt = USER_PROMPT_TEMPLATE.format(
            context=context,
            question=question
        )

        # ----------------------------------------------
        # Generate answer
        # ----------------------------------------------

        answer = self.llm_client.generate_response(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=user_prompt,
            temperature=self.temperature,
            max_tokens=self.max_output_tokens
        )

        if not isinstance(answer, str) or not answer.strip():

            raise ValueError(
                f"Gemini returned an empty answer for: {question}"
            )

        return {
            "question": question,
            "answer": answer.strip(),
            "sources": sources
        }

    # ==================================================
    # 5. COMBINE SOURCES WITHOUT DUPLICATES
    # ==================================================

    @staticmethod
    def _combine_sources(
        question_results: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:

        combined_sources = []
        seen_chunks = set()

        for result in question_results:

            for source in result.get("sources", []):

                chunk_id = source.get("chunk_id")

                if chunk_id:

                    if chunk_id in seen_chunks:
                        continue

                    seen_chunks.add(chunk_id)

                combined_sources.append(source)

        return combined_sources

    # ==================================================
    # 6. MAIN QUESTION ANSWERING METHOD
    # ==================================================

    def answer_question(
        self,
        question: str,
        top_k: Optional[int] = None,
        document_ids: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Main entry point called by the API.

        Supports one or multiple questions.

        Each question is independently retrieved and sent
        to Gemini to generate its own answer.
        """

        # ----------------------------------------------
        # Validate question
        # ----------------------------------------------

        if not isinstance(question, str) or not question.strip():

            raise ValueError(
                "Question cannot be empty."
            )

        if self.retriever is None:

            raise RuntimeError(
                "SemanticRetriever was not injected."
            )

        # ----------------------------------------------
        # Validate top_k
        # ----------------------------------------------

        if top_k is None:
            top_k = self.default_top_k

        if (
            not isinstance(top_k, int)
            or isinstance(top_k, bool)
            or top_k <= 0
        ):

            raise ValueError(
                "top_k must be a positive integer."
            )

        # ----------------------------------------------
        # Validate selected documents
        # ----------------------------------------------

        document_ids = self._normalize_document_ids(
            document_ids
        )

        if document_ids is not None and not document_ids:

            return {
                "question": question,
                "answer": (
                    "Please select at least one document "
                    "before asking a question."
                ),
                "sources": [],
                "question_results": []
            }

        # ----------------------------------------------
        # Split questions
        # ----------------------------------------------

        questions = self.split_questions(question)

        if not questions:

            raise ValueError(
                "No valid questions were identified."
            )

        print(
            f"\n[RAG] Processing {len(questions)} question(s)."
        )

        # ----------------------------------------------
        # Process questions independently
        # ----------------------------------------------

        question_results = []

        for index, individual_question in enumerate(
            questions,
            start=1
        ):

            print(
                f"\n[RAG] Question {index}/{len(questions)}: "
                f"{individual_question}"
            )

            try:

                result = self._answer_single_question(
                    question=individual_question,
                    top_k=top_k,
                    document_ids=document_ids
                )

            except Exception as error:

                print(
                    f"[RAG] Question {index} failed: {error}"
                )

                result = {
                    "question": individual_question,
                    "answer": (
                        "An error occurred while processing "
                        "this question. Please try again."
                    ),
                    "sources": [],
                    "error": str(error)
                }

            question_results.append(result)

        # ----------------------------------------------
        # Combine individual answers
        # ----------------------------------------------

        answer_parts = []

        for index, result in enumerate(
            question_results,
            start=1
        ):

            answer_parts.append(
                f"### {index}. {result['question']}\n\n"
                f"{result['answer']}"
            )

        combined_answer = "\n\n---\n\n".join(
            answer_parts
        )

        # ----------------------------------------------
        # Combine source information
        # ----------------------------------------------

        combined_sources = self._combine_sources(
            question_results
        )

        # ----------------------------------------------
        # Final response
        # ----------------------------------------------

        return {
            "question": question,
            "answer": combined_answer,
            "sources": combined_sources,
            "question_results": question_results
        }
