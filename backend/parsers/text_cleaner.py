"""
Text cleaning utilities.
"""

import re


class TextCleaner:
    """
    Cleans extracted document text.
    """

    @staticmethod
    def clean(text: str) -> str:

        text = re.sub(r"\s+", " ", text)

        text = text.strip()

        return text
