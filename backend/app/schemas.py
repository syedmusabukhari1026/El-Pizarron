from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, field_validator


class UserCreate(BaseModel):
    email: str = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=6, max_length=128)
    role: str = Field(default="coach", max_length=50)

    @field_validator("email")
    @classmethod
    def validate_email_format(cls, value: str) -> str:
        cleaned_email = value.strip().lower()
        if "@" not in cleaned_email or "." not in cleaned_email.split("@")[-1]:
            raise ValueError("Invalid email address format")
        return cleaned_email


class UserLogin(BaseModel):
    email: str = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.strip().lower()


class UserResponse(BaseModel):
    id: int
    email: str
    role: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class TacticCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    opponent: str = Field(..., min_length=1, max_length=200)
    formation: str = Field(..., min_length=1, max_length=50)
    notes: str | None = None
    secret_lineup: str | None = None
    status: str = Field(default="DRAFT", max_length=50)


class TacticUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    opponent: str | None = Field(default=None, min_length=1, max_length=200)
    formation: str | None = Field(default=None, min_length=1, max_length=50)
    notes: str | None = None
    secret_lineup: str | None = None
    status: str | None = Field(default=None, max_length=50)


class TacticResponse(BaseModel):
    id: int
    title: str
    opponent: str
    formation: str
    notes: str | None = None
    secret_lineup: str | None = None
    status: str
    owner_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class MessageResponse(BaseModel):
    message: str