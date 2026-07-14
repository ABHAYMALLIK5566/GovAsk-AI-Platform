from datetime import date
from typing import Optional

from pydantic import BaseModel, field_validator

class DocumentMetadataIn(BaseModel):
    department_code: str
    service_code: Optional[str] = None
    document_type: Optional[str] = None
    title: Optional[str] = None
    law: Optional[str] = None
    rule: Optional[str] = None
    procedure_summary: Optional[str] = None
    required_documents: Optional[str] = None
    government_fee: Optional[str] = None
    timeline: Optional[str] = None
    office: Optional[str] = None
    contact: Optional[str] = None
    version: str = "1.0"
    effective_date: Optional[date] = None
    language: str = "en"
    keywords: Optional[list[str]] = None
    source_url: Optional[str] = None

    @field_validator("department_code")
    @classmethod
    def not_empty(cls, v):
        if not v.strip():
            raise ValueError("department_code is required")
        return v.strip()

class DocumentApprovalRequest(BaseModel):
    status: str

    @field_validator("status")
    @classmethod
    def validate_status(cls, v):
        if v not in {"approved", "rejected", "archived", "pending"}:
            raise ValueError("status must be one of approved, rejected, archived, pending")
        return v
