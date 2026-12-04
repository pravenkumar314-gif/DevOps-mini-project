"""
File validation utilities.
"""

from pathlib import Path


ALLOWED_EXTENSIONS = {
    ".pdf",
    ".docx",
}


def validate_file(file_path: str) -> bool:
    """
    Validate uploaded file extension.
    """

    extension = Path(file_path).suffix.lower()

    return extension in ALLOWED_EXTENSIONS
