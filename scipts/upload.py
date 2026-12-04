"""
Upload Test Script

This script processes a resume using DocumentService
and verifies that vectors are stored in ChromaDB.
"""

from pathlib import Path
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

sys.path.append(str(PROJECT_ROOT))
from backend.services.document_service import DocumentService
from backend.vectorstore.chroma_service import ChromaService


def main():

    # Change this path to your resume
    resume_path = Path("/mnt/Project/ai/3PigeonAI/Priyan_S_ATS_Resume.docx")

    if not resume_path.exists():
        print(f"❌ File not found: {resume_path}")
        return

    print("=" * 60)
    print("Processing Resume...")
    print("=" * 60)

    document_service = DocumentService()

    result = document_service.process_document(
        resume_path
    )

    print("\n✅ Document Processed Successfully\n")

    print(result)

    db = ChromaService()

    print("\n" + "=" * 60)
    print("ChromaDB Verification")
    print("=" * 60)

    print("Vectors Stored:", db.count())


if __name__ == "__main__":
    main()