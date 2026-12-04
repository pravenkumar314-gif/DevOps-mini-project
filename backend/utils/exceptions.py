"""
Custom Exceptions
"""


class DocumentProcessingError(Exception):
    """
    Raised when document processing fails.
    """
    pass


class ParsingError(Exception):
    """
    Raised when parsing fails.
    """
    pass


class EmbeddingError(Exception):
    """
    Raised when embedding generation fails.
    """
    pass


class VectorStoreError(Exception):
    """
    Raised when ChromaDB fails.
    """
    pass


class LLMServiceError(Exception):
    """
    Raised when the LLM fails.
    """
    pass