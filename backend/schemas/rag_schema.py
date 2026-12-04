from pydantic import BaseModel
from typing import List


class Source(BaseModel):
    document_name: str
    chunk_id: int
    chunk_index: int


class QuestionRequest(BaseModel):
    question: str


class QuestionResponse(BaseModel):
    answer: str
    sources: List[Source]