"""Create or promote a coordinator/admin user by phone."""

import argparse
import asyncio

from sqlalchemy import select

from app.core.config import get_settings
from app.db.models.enums import UserRole
from app.db.models.user import User
from app.db.session import AsyncSessionLocal


async def main(phone: str, role: UserRole) -> None:
    get_settings()
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User).where(User.phone == phone))
        user = result.scalar_one_or_none()
        if user is None:
            user = User(phone=phone, role=role, is_phone_verified=True)
            session.add(user)
        else:
            user.role = role
            user.is_phone_verified = True
        await session.commit()
        print(f"User {phone} set to role={role.value}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--phone", required=True)
    parser.add_argument("--role", choices=["coordinator", "admin"], default="coordinator")
    args = parser.parse_args()
    asyncio.run(main(args.phone, UserRole(args.role)))