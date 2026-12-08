from fastapi import APIRouter
from pydantic import Field

from app.core.deps import DbSession, RedisClient
from app.schemas.common import APIModel, DevOTPResponse, OTPRequest, OTPVerify, TokenPair
from app.schemas.user import LoginWithPassword, RegisterWithPassword, UserPublic
from app.services import auth as auth_service

router = APIRouter(prefix="/auth", tags=["auth"])


class RefreshRequest(APIModel):
    refresh_token: str = Field(min_length=10)


@router.post("/otp/request", response_model=DevOTPResponse)
async def request_otp(body: OTPRequest, redis: RedisClient) -> DevOTPResponse:
    dev_otp = await auth_service.request_phone_otp(redis, body.phone)
    return DevOTPResponse(
        message="OTP sent if phone is valid",
        dev_otp=dev_otp,
    )


@router.post("/otp/verify", response_model=TokenPair)
async def verify_otp(body: OTPVerify, db: DbSession, redis: RedisClient) -> TokenPair:
    _, tokens, _ = await auth_service.verify_phone_and_issue_tokens(db, redis, body.phone, body.otp)
    return tokens


@router.post("/register", response_model=UserPublic, status_code=201)
async def register(body: RegisterWithPassword, db: DbSession) -> UserPublic:
    user = await auth_service.register_with_password(db, body.phone, body.password, body.email)
    return UserPublic.model_validate(user)


@router.post("/login", response_model=TokenPair)
async def login(body: LoginWithPassword, db: DbSession) -> TokenPair:
    return await auth_service.login_with_password(db, body.phone, body.password)


@router.post("/refresh", response_model=TokenPair)
async def refresh(body: RefreshRequest, db: DbSession) -> TokenPair:
    return await auth_service.refresh_tokens(db, body.refresh_token)