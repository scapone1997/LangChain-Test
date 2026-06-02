from pydantic import BaseModel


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
    sources: list[Source]

class UserUpdateRequest(BaseModel):
    given_name: str
    family_name: str
    email: str