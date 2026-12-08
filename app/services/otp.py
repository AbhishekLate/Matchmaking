import random
import string

import structlog

from app.core.config import get_settings

logger = structlog.get_logger(__name__)


def _otp_key(phone: str) -> str:
    return f"otp:{phone}"


def generate_otp(length: int = 6) -> str:
    return "".join(random.choices(string.digits, k=length))


async def store_otp(redis, phone: str, otp: str) -> None:
    settings = get_settings()
    await redis.set(_otp_key(phone), otp, ex=settings.otp_expire_seconds)


async def verify_otp(redis, phone: str, otp: str) -> bool:
    stored = await redis.get(_otp_key(phone))
    if stored is None or stored != otp:
        return False
    await redis.delete(_otp_key(phone))
    return True


async def send_otp_sms(phone: str, otp: str) -> None:
    """Hook for SMS provider (MSG91, Twilio, AWS SNS). Dev mode logs only."""
    settings = get_settings()
    if settings.otp_dev_mode:
        logger.info("otp_dev_delivery", phone=phone, otp=otp)
        return
    logger.warning("otp_sms_not_configured", phone=phone)