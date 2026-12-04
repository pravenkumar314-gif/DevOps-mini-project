import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

sys.path.append(str(PROJECT_ROOT))
from backend.parsers.parser_factory import ParserFactory
from backend.parsers.text_cleaner import TextCleaner

file_path = "/home/priyan/Downloads/resume1.pdf"

parser = ParserFactory.get_parser(file_path)
raw_text = parser.extract_text(file_path)
clean_text = TextCleaner.clean(raw_text)

print(clean_text[:500])
