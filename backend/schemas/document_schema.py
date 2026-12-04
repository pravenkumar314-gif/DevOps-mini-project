from pydantic import BaseModel


class DocumentResponse(BaseModel):
    filename: str
    characters: int
    processed_file: str
    text: str
