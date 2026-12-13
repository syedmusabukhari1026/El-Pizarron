from datetime import datetime
from typing import Any
from pydantic import BaseModel, EmailStr, Field, field_validator


class APIResponse(BaseModel):
    success: bool
    message: str
    data: Any = None


class UserRegister(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)
    role: str = Field(default="user", pattern="^(user|admin)$")
    club: str = Field(default="FC Barcelona", pattern="^(FC Barcelona|Real Madrid)$")
    manager_email: EmailStr | None = None

    @field_validator("username", mode="before")
    @classmethod
    def validate_username(cls, value):
        if not isinstance(value, str):
            raise ValueError("Username is required")
        cleaned = value.strip()
        if len(cleaned) < 3:
            raise ValueError("Username must be at least 3 characters")
        if "@" in cleaned:
            raise ValueError("Username must be separate from your email address (do not include '@')")
        return cleaned

    @field_validator("manager_email", mode="before")
    @classmethod
    def normalize_optional_manager_email(cls, value):
        if value is None:
            return None
        if isinstance(value, str) and value.strip() == "":
            return None
        return value.strip().lower() if isinstance(value, str) else value


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=128)


class PasswordChangeRequest(BaseModel):
    old_password: str = Field(..., min_length=1, max_length=128)
    new_password: str = Field(..., min_length=6, max_length=128)


class AssignCoachRequest(BaseModel):
    coach_email: EmailStr


class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr
    role: str
    club: str = "FC Barcelona"
    manager_id: int | None = None
    manager_email: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class TacticCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=150)
    opponent: str = Field(..., min_length=1, max_length=150)
    formation: str = Field(..., min_length=1, max_length=50)
    notes: str | None = None
    secret_lineup: str = Field(..., min_length=1)
    opponent_lineup_analysis: str | None = None
    status: str = Field(default="DRAFT", max_length=30)


class TacticUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=150)
    opponent: str | None = Field(default=None, min_length=1, max_length=150)
    formation: str | None = Field(default=None, min_length=1, max_length=50)
    notes: str | None = None
    secret_lineup: str | None = Field(default=None, min_length=1)
    opponent_lineup_analysis: str | None = None
    status: str | None = Field(default=None, max_length=30)


class TacticResponse(BaseModel):
    id: int
    title: str
    opponent: str
    formation: str
    notes: str | None
    secret_lineup: str
    opponent_lineup_analysis: str | None = None
    status: str
    owner_id: int
    owner_username: str | None = None
    owner_email: str | None = None
    owner_club: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
