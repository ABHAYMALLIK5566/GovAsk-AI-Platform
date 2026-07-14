from typing import Optional

from pydantic import BaseModel, field_validator

class ChatRequest(BaseModel):
    query: str
    department_code: Optional[str] = None

    @field_validator("query")
    @classmethod
    def validate_query(cls, v):
        v = v.strip()
        if not v:
            raise ValueError("query cannot be empty")
        if len(v) > 4000:
            raise ValueError("query must be 4000 characters or fewer")
        return v

class SourceDocument(BaseModel):
    document_id: int
    title: Optional[str] = None
    office: Optional[str] = None
    source_url: Optional[str] = None
    similarity: Optional[float] = None

class ChatResponse(BaseModel):
    summary: str
    department: Optional[str] = None
    office: Optional[str] = None
    law: Optional[str] = None
    rule: Optional[str] = None
    procedure: Optional[list[str]] = None
    required_documents: Optional[list[str]] = None
    government_fee: Optional[str] = None
    timeline: Optional[str] = None
    contact: Optional[str] = None
    forms: Optional[list[str]] = None
    notes: Optional[str] = None
    sources: list[SourceDocument] = []
    confidence: float
    verified: bool
