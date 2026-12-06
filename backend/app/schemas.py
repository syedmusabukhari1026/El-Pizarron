from datetime import datetime
from typing import Any
from pydantic import BaseModel, EmailStr, Field


class APIResponse(BaseModel):
    success: bool
    message: str
    data: Any = None


class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)
    role: str = Field(default="user", pattern="^(user|admin)$")


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=128)


class PasswordChangeRequest(BaseModel):
    old_password: str = Field(..., min_length=1, max_length=128)
    new_password: str = Field(..., min_length=6, max_length=128)


class UserResponse(BaseModel):
    id: int
    email: EmailStr
    role: str
    created_at: datetime

    model_config = {"from_attributes": True}


class TacticCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=150)
    opponent: str = Field(..., min_length=1, max_length=150)
    formation: str = Field(..., min_length=1, max_length=50)
    notes: str | None = None
    secret_lineup: str = Field(..., min_length=1)
    status: str = Field(default="DRAFT", max_length=30)


class TacticUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=150)
    opponent: str | None = Field(default=None, min_length=1, max_length=150)
    formation: str | None = Field(default=None, min_length=1, max_length=50)
    notes: str | None = None
    secret_lineup: str | None = Field(default=None, min_length=1)
    status: str | None = Field(default=None, max_length=30)


class TacticResponse(BaseModel):
    id: int
    title: str
    opponent: str
    formation: str
    notes: str | None
    secret_lineup: str
    status: str
    owner_id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
