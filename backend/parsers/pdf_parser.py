"""
PDF document parser.
"""

import fitz

from backend.parsers.base_parser import BaseParser


class PDFParser(BaseParser):
    """
    Parser for PDF documents.
    """

    def extract_text(self, file_path: str) -> str:

        document = fitz.open(file_path)

        extracted_text = ""

        for page in document:
            extracted_text += page.get_text()

        document.close()

        return extracted_text
