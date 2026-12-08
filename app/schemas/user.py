import uuid
from datetime import datetime

from pydantic import EmailStr, Field

from app.db.models.enums import UserRole
from app.schemas.common import APIModel


class UserPublic(APIModel):
    id: uuid.UUID
    phone: str
    email: EmailStr | None
    role: UserRole
    is_phone_verified: bool
    created_at: datetime


class RegisterWithPassword(APIModel):
    phone: str = Field(min_length=8, max_length=20)
    email: EmailStr | None = None
    password: str = Field(min_length=8, max_length=128)


class LoginWithPassword(APIModel):
    phone: str
    password: str