"""
Factory for selecting document parsers.
"""

from pathlib import Path

from backend.parsers.pdf_parser import PDFParser
from backend.parsers.docx_parser import DOCXParser


class ParserFactory:
    """
    Returns the appropriate parser.
    """

    @staticmethod
    def get_parser(file_path: str):

        extension = Path(file_path).suffix.lower()

        if extension == ".pdf":
            return PDFParser()

        if extension == ".docx":
            return DOCXParser()

        raise ValueError(
            f"Unsupported file type: {extension}"
        )
