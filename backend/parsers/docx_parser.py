"""
DOCX document parser.
"""

from docx import Document

from backend.parsers.base_parser import BaseParser


class DOCXParser(BaseParser):
    """
    Parser for DOCX documents.
    """

    def extract_text(self, file_path: str) -> str:

        document = Document(file_path)

        extracted_text = "\n".join(
            paragraph.text
            for paragraph in document.paragraphs
        )

        return extracted_text
