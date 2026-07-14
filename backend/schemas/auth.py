import re

from pydantic import BaseModel, EmailStr, field_validator

from routes.rbac import ROLE_HIERARCHY

PASSWORD_POLICY = re.compile(
    r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&_\-#])[A-Za-z\d@$!%*?&_\-#]{8,72}$"
)

class SignupRequest(BaseModel):
    name: str
    email: EmailStr
    password: str

    @field_validator("name")
    @classmethod
    def validate_name(cls, v):
        v = v.strip()
        if len(v) < 2:
            raise ValueError("Name must be at least 2 characters")
        if len(v) > 64:
            raise ValueError("Name must be 64 characters or fewer")
        if not re.match(r"^[a-zA-Z\s\-'.]+$", v):
            raise ValueError("Name contains invalid characters")
        return v

    @field_validator("password")
    @classmethod
    def validate_password(cls, v):
        if not PASSWORD_POLICY.match(v):
            raise ValueError(
                "Password must be 8-72 characters and include uppercase, "
                "lowercase, a digit, and a special character."
            )
        return v

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

    @field_validator("password")
    @classmethod
    def validate_password(cls, v):
        if len(v) > 128:
            raise ValueError("Password too long")
        return v

class SetRoleRequest(BaseModel):
    role: str

    @field_validator("role")
    @classmethod
    def validate_role(cls, v):

        if v not in ROLE_HIERARCHY:
            raise ValueError(f"Invalid role. Must be one of: {', '.join(ROLE_HIERARCHY)}")
        return v
