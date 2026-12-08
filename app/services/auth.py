from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError, ValidationAppError
from app.core.security import create_access_token, create_refresh_token, hash_password, verify_password
from app.db.models.enums import UserRole
from app.db.models.user import User
from app.schemas.common import TokenPair
from app.services.otp import generate_otp, send_otp_sms, store_otp, verify_otp


async def request_phone_otp(redis, phone: str) -> str | None:
    otp = generate_otp()
    await store_otp(redis, phone, otp)
    await send_otp_sms(phone, otp)
    from app.core.config import get_settings

    if get_settings().otp_dev_mode:
        return otp
    return None


async def verify_phone_and_issue_tokens(
    db: AsyncSession, redis, phone: str, otp: str
) -> tuple[User, TokenPair, str | None]:
    if not await verify_otp(redis, phone, otp):
        raise ValidationAppError("Invalid or expired OTP", code="invalid_otp")

    result = await db.execute(select(User).where(User.phone == phone))
    user = result.scalar_one_or_none()
    if user is None:
        user = User(phone=phone, role=UserRole.MEMBER, is_phone_verified=True)
        db.add(user)
        await db.flush()
    else:
        user.is_phone_verified = True

    await db.commit()
    await db.refresh(user)
    tokens = TokenPair(
        access_token=create_access_token(user.id, role=user.role.value),
        refresh_token=create_refresh_token(user.id),
    )
    return user, tokens, None


async def register_with_password(
    db: AsyncSession, phone: str, password: str, email: str | None
) -> User:
    existing = await db.execute(select(User).where(User.phone == phone))
    if existing.scalar_one_or_none():
        raise ConflictError("Phone already registered", code="phone_exists")

    user = User(
        phone=phone,
        email=email,
        password_hash=hash_password(password),
        role=UserRole.MEMBER,
        is_phone_verified=False,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


async def login_with_password(db: AsyncSession, phone: str, password: str) -> TokenPair:
    result = await db.execute(select(User).where(User.phone == phone))
    user = result.scalar_one_or_none()
    if user is None or not user.password_hash or not verify_password(password, user.password_hash):
        raise ValidationAppError("Invalid credentials", code="invalid_credentials")
    if not user.is_active:
        raise ValidationAppError("Account inactive", code="inactive")

    return TokenPair(
        access_token=create_access_token(user.id, role=user.role.value),
        refresh_token=create_refresh_token(user.id),
    )


async def refresh_tokens(db: AsyncSession, refresh_token: str) -> TokenPair:
    from app.core.security import decode_token

    try:
        payload = decode_token(refresh_token)
    except ValueError as exc:
        raise ValidationAppError("Invalid refresh token", code="invalid_refresh") from exc
    if payload.get("type") != "refresh":
        raise ValidationAppError("Invalid refresh token type", code="invalid_refresh")

    from uuid import UUID

    user_id = UUID(payload["sub"])
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if user is None or not user.is_active:
        raise NotFoundError("User not found", code="user_not_found")

    return TokenPair(
        access_token=create_access_token(user.id, role=user.role.value),
        refresh_token=create_refresh_token(user.id),
    )