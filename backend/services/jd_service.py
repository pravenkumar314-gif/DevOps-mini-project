

from pathlib import Path
import shutil

from backend.parsers.parser_factory import ParserFactory
from backend.parsers.text_cleaner import TextCleaner
from backend.utils.file_validator import validate_file
from backend.utils.chunker import TextChunker
from backend.utils.chunk_storage import ChunkStorage
from backend.embeddings.embedding_service import EmbeddingService
from backend.utils.embedding_storage import EmbeddingStorage
from backend.vectorstore.chroma_service import ChromaService
from backend.core.settings import settings


from backend.utils.exceptions import (
    DocumentProcessingError,
    ParsingError,
    EmbeddingError,
    VectorStoreError
)



UPLOAD_FOLDER = "data/uploads"
PROCESSED_FOLDER = "data/processed"




class JDService:

    @staticmethod
    def process_document(file) -> dict:
        try:

            file_name = file.filename

            upload_path = Path(UPLOAD_FOLDER) / file_name

            with open(upload_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)

            if not validate_file(str(upload_path)):
                upload_path.unlink(missing_ok=True)

                raise ValueError("Unsupported file type.")

            try:

                parser = ParserFactory.get_parser(
                    str(upload_path)
                )

                raw_text = parser.extract_text(
                    str(upload_path)
                )

            except Exception as error:

                raise ParsingError(
                    f"Failed to parse document: {error}"
                )

            clean_text = TextCleaner.clean(raw_text)

            output_file = Path(PROCESSED_FOLDER) / f"{upload_path.stem}.txt"

            with open(output_file, "w", encoding="utf-8") as text_file:
                text_file.write(clean_text)
            #creates the chunker
        
            chunker = TextChunker(
            chunk_size=500,
            overlap=100)

            chunk_texts = chunker.split(clean_text)
            #Convert to structured chunks
            structured_chunks = []

            for index, chunk in enumerate(chunk_texts):

                structured_chunks.append(
                    {
                        "chunk_id": index + 1,
                        "chunk_index": index,
                        "document_name": file_name,
                        "text": chunk
                    }
                )
            chunk_file = ChunkStorage.save(
                file_name,
                structured_chunks
            )
            embedding_service = EmbeddingService()
            try:

                embedded_chunks = (
                    embedding_service.generate_embeddings(
                        structured_chunks
                    )
                )

            except Exception as error:

                raise EmbeddingError(
                    f"Embedding generation failed: {error}"
                )
            embedding_file = (
                EmbeddingStorage.save(
                file_name,
                embedded_chunks
                )
            )

            chroma_service = ChromaService(
                    settings.JD_COLLECTION
                )
            chroma_service.delete_document(file_name)
            try:

                chroma_service.delete_document(
                    file_name
                )

                chroma_service.add_embeddings(
                    embedded_chunks
                )

            except Exception as error:

                raise VectorStoreError(
                    f"Failed to store vectors: {error}"
                )

            return {
                "filename": file_name,
                "characters": len(clean_text),
                "total_chunks": len(structured_chunks),
                "processed_file": str(output_file),
                "chunk_file": chunk_file,
                "embedding_file": embedding_file,
                "vectors_in_database": chroma_service.count()
                }
        except Exception as error:

                raise DocumentProcessingError(
                    str(error)
                )
