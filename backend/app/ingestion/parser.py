
import json
import time
import uuid
from pathlib import Path
from typing import Any, Dict, Optional

from docling.document_converter import (
    DocumentConverter,
    PdfFormatOption,
)
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions


class DocumentParser:
    """
    Parses supported documents using Docling.

    PDF OCR and table extraction remain enabled.
    The DocumentConverter is initialized once and reused.
    """

    SUPPORTED_EXTENSIONS = {
        ".pdf",
        ".docx",
        ".pptx",
        ".xlsx",
        ".csv",
        ".html",
        ".htm",
        ".md",
        ".png",
        ".jpg",
        ".jpeg",
        ".tiff",
        ".bmp",
        ".txt",
    }

    def __init__(
        self,
        output_dir: str = "./data/parsed",
    ):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Configure PDF processing.
        # Keep both OCR and table extraction enabled.
        pdf_options = PdfPipelineOptions()
        pdf_options.do_ocr = True
        pdf_options.do_table_structure = True

        # Initialize the converter once.
        # Reusing it avoids repeated initialization overhead.
        self.converter = DocumentConverter(
            format_options={
                InputFormat.PDF: PdfFormatOption(
                    pipeline_options=pdf_options
                )
            }
        )

        print("[DocumentParser] Initialized successfully.")
        print("[DocumentParser] PDF OCR: enabled")
        print("[DocumentParser] PDF table extraction: enabled")

    def parse_document(self, file_path: str) -> Dict[str, Any]:
        """
        Parse a document and return the structure expected by
        the existing ingestion pipeline.
        """

        start_time = time.perf_counter()
        timings = {
            "validation_seconds": 0.0,
            "conversion_seconds": 0.0,
            "markdown_export_seconds": 0.0,
            "json_export_seconds": 0.0,
            "total_seconds": 0.0,
        }

        path = Path(file_path)

        try:
            # -----------------------------------------
            # 1. Validate file
            # -----------------------------------------
            stage_start = time.perf_counter()

            if not path.exists():
                raise FileNotFoundError(
                    f"File does not exist: {path}"
                )

            if not path.is_file():
                raise ValueError(
                    f"Provided path is not a file: {path}"
                )

            extension = path.suffix.lower()

            if extension not in self.SUPPORTED_EXTENSIONS:
                raise ValueError(
                    f"Unsupported file extension: {extension}"
                )

            if path.stat().st_size == 0:
                raise ValueError("Uploaded file is empty.")

            document_id = str(uuid.uuid4())

            timings["validation_seconds"] = (
                time.perf_counter() - stage_start
            )

            # -----------------------------------------
            # 2. Handle TXT separately
            # -----------------------------------------
            if extension == ".txt":
                content = path.read_text(
                    encoding="utf-8",
                    errors="replace",
                )

                markdown_path = (
                    self.output_dir / f"{document_id}.md"
                )

                json_path = (
                    self.output_dir / f"{document_id}.json"
                )

                markdown_path.write_text(
                    content,
                    encoding="utf-8",
                )

                structured_data = {
                    "filename": path.name,
                    "document_id": document_id,
                    "content": content,
                    "file_type": "txt",
                }

                with json_path.open(
                    "w",
                    encoding="utf-8",
                ) as json_file:
                    json.dump(
                        structured_data,
                        json_file,
                        ensure_ascii=False,
                        indent=2,
                    )

                timings["total_seconds"] = (
                    time.perf_counter() - start_time
                )

                return {
                    "success": True,
                    "filename": path.name,
                    "document_id": document_id,
                    "docling_document": None,
                    "content": content,
                    "structured_data": structured_data,
                    "markdown_path": str(markdown_path),
                    "json_path": str(json_path),
                    "page_count": 0,
                    "processing_times": timings,
                    "file_type": extension.lstrip("."),
                }

            # -----------------------------------------
            # 3. Convert document using Docling
            # -----------------------------------------
            conversion_start = time.perf_counter()

            conversion_result = self.converter.convert(
                str(path)
            )

            docling_document = conversion_result.document

            if docling_document is None:
                raise RuntimeError(
                    "Docling conversion returned an empty document."
                )

            timings["conversion_seconds"] = (
                time.perf_counter() - conversion_start
            )

            # -----------------------------------------
            # 4. Export Markdown
            # -----------------------------------------
            markdown_start = time.perf_counter()

            content = docling_document.export_to_markdown()

            markdown_path = (
                self.output_dir / f"{document_id}.md"
            )

            markdown_path.write_text(
                content,
                encoding="utf-8",
            )

            timings["markdown_export_seconds"] = (
                time.perf_counter() - markdown_start
            )

            # -----------------------------------------
            # 5. Export structured JSON
            # -----------------------------------------
            json_start = time.perf_counter()

            structured_data = docling_document.export_to_dict()

            json_path = (
                self.output_dir / f"{document_id}.json"
            )

            with json_path.open(
                "w",
                encoding="utf-8",
            ) as json_file:
                json.dump(
                    structured_data,
                    json_file,
                    ensure_ascii=False,
                    indent=2,
                    default=str,
                )

            timings["json_export_seconds"] = (
                time.perf_counter() - json_start
            )

            # -----------------------------------------
            # 6. Calculate page count
            # -----------------------------------------
            pages = getattr(
                docling_document,
                "pages",
                None,
            )

            page_count = len(pages) if pages is not None else 0

            # -----------------------------------------
            # 7. Return existing pipeline structure
            # -----------------------------------------
            timings["total_seconds"] = (
                time.perf_counter() - start_time
            )

            print(
                f"\n[DocumentParser] Parsed: {path.name}"
            )
            print(
                f"[DocumentParser] Conversion: "
                f"{timings['conversion_seconds']:.2f}s"
            )
            print(
                f"[DocumentParser] Markdown export: "
                f"{timings['markdown_export_seconds']:.2f}s"
            )
            print(
                f"[DocumentParser] JSON export: "
                f"{timings['json_export_seconds']:.2f}s"
            )
            print(
                f"[DocumentParser] Total: "
                f"{timings['total_seconds']:.2f}s"
            )

            return {
                "success": True,
                "filename": path.name,
                "document_id": document_id,
                "docling_document": docling_document,
                "content": content,
                "structured_data": structured_data,
                "markdown_path": str(markdown_path),
                "json_path": str(json_path),
                "page_count": page_count,
                "processing_times": timings,
                "file_type": extension.lstrip("."),
            }

        except Exception as error:
            timings["total_seconds"] = (
                time.perf_counter() - start_time
            )

            print(
                f"[DocumentParser] Failed: {path.name}"
            )
            print(
                f"[DocumentParser] Error: {error}"
            )

            return {
                "success": False,
                "filename": path.name,
                "document_id": None,
                "docling_document": None,
                "content": None,
                "structured_data": None,
                "markdown_path": None,
                "json_path": None,
                "page_count": 0,
                "processing_times": timings,
                "error": str(error),
            }
