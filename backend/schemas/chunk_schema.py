"""
Chunk response schemas.
"""

from pydantic import BaseModel


class ChunkData(BaseModel):
    chunk_id: int
    chunk_index: int
    document_name: str
    text: str


class ChunkResponse(BaseModel):
    filename: str
    total_chunks: int
    chunks: list[ChunkData]
