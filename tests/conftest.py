import os

# Must be set before app.db.session creates the engine.
os.environ.setdefault("TESTING", "1")

import uuid

import pytest
from httpx import ASGITransport, AsyncClient

from app.infrastructure.redis_client import close_redis, init_redis
from app.main import app


@pytest.fixture
def unique_phone():
    return f"+91{uuid.uuid4().int % 10**10:010d}"


@pytest.fixture
async def client():
    await init_redis()
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    await close_redis()