"""
Utilities for saving document chunks.
"""

import json

from backend.utils.file_paths import FilePaths


class ChunkStorage:
    """
    Save document chunks to disk.
    """

    @staticmethod
    def save(
        document_type: str,
        document_name: str,
        chunks: list[dict]
    ) -> str:
        """
        Save chunks for Resume or JD.
        """

        output_path = FilePaths.chunk_path(
            document_type,
            document_name
        )

        with open(
            output_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                chunks,
                file,
                indent=4,
                ensure_ascii=False
            )

        return str(output_path)