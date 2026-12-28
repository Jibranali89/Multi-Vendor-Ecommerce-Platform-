"""Pydantic schemas = what the API accepts and returns (validation layer)."""
from typing import Optional
from pydantic import BaseModel, EmailStr, Field
from app.models.user import Role

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)
    full_name: str = Field(min_length=2)
    phone: Optional[str] = None
    role: Role = Role.customer  # admin cannot be self-registered (checked in router)

class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    phone: Optional[str] = None
    role: Role
    is_verified: bool = False
    model_config = {"from_attributes": True}

class ProfileUpdate(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    phone: Optional[str] = Field(default=None, max_length=20)

class PasswordChangeIn(BaseModel):
    current_password: str = Field(min_length=1)
    new_password: str = Field(min_length=6)

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: Role

class VerifyIn(BaseModel):
    token: str

class ResendIn(BaseModel):
    email: EmailStr

class MessageOut(BaseModel):
    detail: str
