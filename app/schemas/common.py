from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field

T = TypeVar("T")


class APIModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class PaginatedResponse(APIModel, Generic[T]):
    items: list[T]
    total: int
    limit: int
    offset: int


class MessageResponse(APIModel):
    message: str


class TokenPair(APIModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class OTPRequest(APIModel):
    phone: str = Field(min_length=8, max_length=20)


class OTPVerify(APIModel):
    phone: str = Field(min_length=8, max_length=20)
    otp: str = Field(min_length=4, max_length=8)


class DevOTPResponse(APIModel):
    message: str
    dev_otp: str | None = None