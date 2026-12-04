"""
Embedding Storage Utility
"""

import json

from backend.utils.file_paths import FilePaths


class EmbeddingStorage:
    """
    Save generated embeddings.
    """

    @staticmethod
    def save(
        document_type: str,
        document_name: str,
        embeddings: list[dict]
    ) -> str:
        """
        Save embeddings for Resume or JD.
        """

        output_path = FilePaths.embedding_path(
            document_type,
            document_name
        )

        with open(
            output_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                embeddings,
                file,
                indent=4,
                ensure_ascii=False
            )

        return str(output_path)