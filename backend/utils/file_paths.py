"""
File Path Utilities

Creates standardized paths for every document type.
"""

from pathlib import Path


class FilePaths:
    """
    Centralized file path generation.
    """

    BASE_UPLOAD = Path("data/uploads")

    BASE_PROCESSED = Path("data/processed")

    BASE_CHUNKS = Path("data/chunks")

    BASE_EMBEDDINGS = Path("data/embeddings")

    @staticmethod
    def upload_path(
        document_type: str,
        filename: str
    ) -> Path:
        """
        Upload location.
        """

        folder = FilePaths.BASE_UPLOAD / document_type

        folder.mkdir(
            parents=True,
            exist_ok=True
        )

        return folder / filename

    @staticmethod
    def processed_path(
        document_type: str,
        filename: str
    ) -> Path:
        """
        Processed text file.
        """

        folder = FilePaths.BASE_PROCESSED / document_type

        folder.mkdir(
            parents=True,
            exist_ok=True
        )

        return folder / f"{Path(filename).stem}.txt"

    @staticmethod
    def chunk_path(
        document_type: str,
        filename: str
    ) -> Path:
        """
        Chunk JSON file.
        """

        folder = FilePaths.BASE_CHUNKS / document_type

        folder.mkdir(
            parents=True,
            exist_ok=True
        )

        return folder / f"{Path(filename).stem}.json"

    @staticmethod
    def embedding_path(
        document_type: str,
        filename: str
    ) -> Path:
        """
        Embedding JSON file.
        """

        folder = FilePaths.BASE_EMBEDDINGS / document_type

        folder.mkdir(
            parents=True,
            exist_ok=True
        )

        return folder / f"{Path(filename).stem}.json"

