"""
Abstract base class for all document parsers.
"""

from abc import ABC, abstractmethod


class BaseParser(ABC):
    """
    Abstract class for document parsers.
    """

    @abstractmethod
    def extract_text(self, file_path: str) -> str:
        """
        Extract text from a document.

        Args:
            file_path (str): Path to the document.

        Returns:
            str: Extracted text.
        """
        pass
