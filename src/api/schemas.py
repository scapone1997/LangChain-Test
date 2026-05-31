from pydantic import BaseModel
from typing import List, Any


class UploadResponse(BaseModel):
    filename: str
    chunks_indexed: int


class QueryRequest(BaseModel):
    question: str


class Source(BaseModel):
    page: int | None
    search_type: str
    score: float


class QueryResponse(BaseModel):
    answer: str
    sources: List[Source]