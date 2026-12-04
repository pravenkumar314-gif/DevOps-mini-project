"""
Document Processing Service

Handles:
- Resume upload
- Job Description upload
- Parsing
- Cleaning
- Chunking
- Embedding generation
- Vector storage
"""


import shutil


from backend.parsers.parser_factory import ParserFactory
from backend.parsers.text_cleaner import TextCleaner

from backend.utils.file_validator import validate_file
from backend.utils.chunker import TextChunker
from backend.utils.chunk_storage import ChunkStorage
from backend.utils.embedding_storage import EmbeddingStorage

from backend.embeddings.embedding_service import EmbeddingService

from backend.vectorstore.chroma_service import ChromaService

from backend.core.settings import settings
from backend.core.document_type import DocumentType
from backend.utils.file_paths import FilePaths


from backend.utils.exceptions import (
    DocumentProcessingError,
    ParsingError,
    EmbeddingError,
    VectorStoreError
)



class DocumentService:


    @staticmethod
    def process_document(
        file,
        document_type: str
    ) -> dict:


        try:

            # ---------------------------------------
            # Validate Document Type
            # ---------------------------------------

            if document_type not in DocumentType.SUPPORTED:

                raise ValueError(
                    f"Unsupported document type: {document_type}"
                )



            # ---------------------------------------
            # Save Uploaded File
            # ---------------------------------------

            file_name = file.filename


            upload_path = FilePaths.upload_path(
                document_type,
                file_name
            )


            with open(
                upload_path,
                "wb"
            ) as buffer:

                shutil.copyfileobj(
                    file.file,
                    buffer
                )



            # ---------------------------------------
            # File Validation
            # ---------------------------------------

            if not validate_file(
                str(upload_path)
            ):

                upload_path.unlink(
                    missing_ok=True
                )

                raise ValueError(
                    "Unsupported file type"
                )



            # ---------------------------------------
            # Parsing
            # ---------------------------------------

            try:

                parser = ParserFactory.get_parser(
                    str(upload_path)
                )


                raw_text = parser.extract_text(
                    str(upload_path)
                )


            except Exception as error:


                raise ParsingError(
                    str(error)
                )




            # ---------------------------------------
            # Text Cleaning
            # ---------------------------------------

            clean_text = TextCleaner.clean(
                raw_text
            )



            processed_path = FilePaths.processed_path(
                document_type,
                file_name
            )


            with open(
                processed_path,
                "w",
                encoding="utf-8"
            ) as output:


                output.write(
                    clean_text
                )



            # ---------------------------------------
            # Chunk Creation
            # ---------------------------------------

            chunker = TextChunker(
                chunk_size=500,
                overlap=100
            )


            chunks = chunker.split(
                clean_text
            )



            structured_chunks = []


            for index, chunk in enumerate(chunks):

                structured_chunks.append(

                    {
                        "chunk_id": index + 1,

                        "chunk_index": index,

                        "document_name": file_name,

                        "text": chunk

                    }

                )



            chunk_file = ChunkStorage.save(

                document_type,

                file_name,

                structured_chunks

            )




            # ---------------------------------------
            # Embeddings
            # ---------------------------------------


            embedding_service = EmbeddingService()


            try:


                embedded_chunks = (
                    embedding_service
                    .generate_embeddings(
                        structured_chunks
                    )
                )


            except Exception as error:


                raise EmbeddingError(
                    str(error)
                )



            embedding_file = EmbeddingStorage.save(

                document_type,

                file_name,

                embedded_chunks

            )




            # ---------------------------------------
            # Vector Database
            # ---------------------------------------


            # ------------------------------------------
            # Decide Collection
            # ------------------------------------------

            if document_type == DocumentType.RESUME:

                collection_name = settings.RESUME_COLLECTION

            elif document_type == DocumentType.JD:

                collection_name = settings.JD_COLLECTION

            else:

                raise ValueError(
                    f"Unsupported document type: {document_type}"
                )

            # ------------------------------------------
            # Create Chroma Service
            # ------------------------------------------

            chroma_service = ChromaService(
                collection_name
            )


            try:


                # Clear previous documents from this document-type collection.
                chroma_service.reset_collection()

                chroma_service.add_embeddings(
                    embedded_chunks
                )


            except Exception as error:


                raise VectorStoreError(
                    str(error)
                )





            # ---------------------------------------
            # Response
            # ---------------------------------------


            return {


                "document_type": document_type,


                "filename": file_name,


                "characters": len(clean_text),


                "total_chunks": len(
                    structured_chunks
                ),


                "processed_file": str(
                    processed_path
                ),


                "chunk_file": chunk_file,


                "embedding_file": embedding_file,


                "collection": collection_name,


                "vectors_in_database":chroma_service.count()

            }




        except Exception as error:


            raise DocumentProcessingError(
                str(error)
            )