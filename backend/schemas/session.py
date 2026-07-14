from pydantic import BaseModel, field_validator

class UpdateSessionRequest(BaseModel):
    title: str

    @field_validator("title")
    @classmethod
    def validate_title(cls, v):
        v = v.strip()
        if not v:
            raise ValueError("Title cannot be empty")
        if len(v) > 100:
            raise ValueError("Title must be 100 characters or fewer")
        return v

class RefreshSchema(BaseModel):
    refresh_token: str

    @field_validator("refresh_token")
    @classmethod
    def not_empty(cls, v):
        if not v.strip():
            raise ValueError("refresh_token is required")
        return v
