
from pathlib import Path
import json
import hashlib

from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.document_converter import (
    DocumentConverter,
    PdfFormatOption
)


class DocumentParser:

    SUPPORTED_FORMATS = {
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
        ".txt"
    }

    def __init__(self, output_dir="data/processed"):

        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        # Configure PDF processing
        pdf_options = PdfPipelineOptions()

        # Enable OCR for scanned/image-based PDF content
        pdf_options.do_ocr = True

        # Enable table structure extraction
        pdf_options.do_table_structure = True

        # Initialize Docling converter
        self.converter = DocumentConverter(
            format_options={
                InputFormat.PDF: PdfFormatOption(
                    pipeline_options=pdf_options
                )
            }
        )

    def validate_file(self, file_path):

        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(
                f"File not found: {path}"
            )

        if not path.is_file():
            raise ValueError(
                "Provided path is not a file"
            )

        if path.suffix.lower() not in self.SUPPORTED_FORMATS:
            raise ValueError(
                f"Unsupported file format: {path.suffix}"
            )

        return path

    def generate_document_id(self, path):

        file_hash = hashlib.sha256()

        with open(path, "rb") as file:

            for block in iter(
                lambda: file.read(1024 * 1024),
                b""
            ):
                file_hash.update(block)

        return file_hash.hexdigest()

    def parse_document(self, file_path):

        # Step 1: Validate file
        path = self.validate_file(file_path)

        print(f"\nProcessing: {path.name}")

        # Step 2: Generate deterministic document ID
        document_id = self.generate_document_id(path)

        # Step 3: Handle plain text separately
        if path.suffix.lower() == ".txt":

            content = path.read_text(
                encoding="utf-8-sig"
            )

            print("Text document processing completed!")

            return {
                "filename": path.name,
                "document_id": document_id,
                "content": content,
                "content_length": len(content),
                "page_count": None,
                "structured_data": None,
                "docling_document": None,
                "markdown_path": None,
                "json_path": None
            }

        # Step 4: Convert document using Docling
        try:

            result = self.converter.convert(
                str(path)
            )

            document = result.document

            # Step 5: Export Markdown
            markdown_content = document.export_to_markdown()

            # Step 6: Export structured JSON
            structured_data = document.export_to_dict()

            # Step 7: Get page count
            page_count = len(document.pages)

            # Step 8: Save Markdown
            markdown_path = (
                self.output_dir / f"{path.stem}.md"
            )

            markdown_path.write_text(
                markdown_content,
                encoding="utf-8"
            )

            # Step 9: Save structured JSON
            json_path = (
                self.output_dir / f"{path.stem}.json"
            )

            with open(
                json_path,
                "w",
                encoding="utf-8"
            ) as file:

                json.dump(
                    structured_data,
                    file,
                    indent=2,
                    ensure_ascii=False,
                    default=str
                )

            print("Document processing completed!")

            # Step 10: Return complete document information
            return {
                "filename": path.name,
                "document_id": document_id,
                "content": markdown_content,
                "content_length": len(markdown_content),
                "page_count": page_count,
                "structured_data": structured_data,
                "docling_document": document,
                "markdown_path": str(markdown_path),
                "json_path": str(json_path)
            }

        except Exception as error:

            print(
                f"Document processing failed: {error}"
            )

            raise


if __name__ == "__main__":

    parser = DocumentParser()

    result = parser.parse_document(
        "data/uploads/sample.pdf"
    )

    print("\n========== DOCUMENT DETAILS ==========")

    print("Filename:", result["filename"])

    print("Document ID:", result["document_id"])

    print("Pages:", result["page_count"])

    print("Characters:", result["content_length"])

    print("\n========== EXTRACTED CONTENT ==========")

    print(result["content"][:3000])

    print("\n========== OUTPUT FILES ==========")

    print("Markdown:", result["markdown_path"])

    print("JSON:", result["json_path"])
