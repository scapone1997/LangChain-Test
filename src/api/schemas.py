import uuid
from datetime import datetime

from pydantic import BaseModel

class UploadResponse(BaseModel):
    filename: str
    chunks_indexed: int
    notebook_id: uuid.UUID

class QueryRequest(BaseModel):
    question: str
    notebook_id: uuid.UUID
    session_id: uuid.UUID | None = None

class Source(BaseModel):
    page: int | None
    search_type: str
    score: float

class QueryResponse(BaseModel):
    answer: str
    sources: list[Source]
    session_id: uuid.UUID

class UserUpdateRequest(BaseModel):
    firstName: str
    lastName: str
    email: str

class NotebookCreate(BaseModel):
    name: str
    description: str | None = None

class NotebookResponse(BaseModel):
    id: uuid.UUID
    name: str
    description: str | None
    created_at: datetime

    model_config = {"from_attributes": True}

class ChatSessionResponse(BaseModel):
    id: uuid.UUID
    notebook_id: uuid.UUID
    title: str | None
    created_at: datetime

    model_config = {"from_attributes": True}

class ChatSessionUpdateRequest(BaseModel):
    title: str

class ChatMessageResponse(BaseModel):
    id: uuid.UUID
    role: str
    content: str
    sources: list[Source] | None
    created_at: datetime

    model_config = {"from_attributes": True}

class DocumentResponse(BaseModel):
    id: uuid.UUID
    filename: str
    chunks_indexed: int
    created_at: datetime

    model_config = {"from_attributes": True}
