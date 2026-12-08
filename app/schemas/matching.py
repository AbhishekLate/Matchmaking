import uuid
from datetime import datetime

from pydantic import Field

from app.db.models.enums import InterestStatus, IntroductionStatus
from app.schemas.common import APIModel


class InterestCreate(APIModel):
    to_profile_id: uuid.UUID
    message: str | None = Field(default=None, max_length=1000)


class InterestPublic(APIModel):
    id: uuid.UUID
    from_profile_id: uuid.UUID
    to_profile_id: uuid.UUID
    status: InterestStatus
    message: str | None
    created_at: datetime
    updated_at: datetime


class InterestRespond(APIModel):
    accept: bool


class MutualMatchPublic(APIModel):
    id: uuid.UUID
    profile_a_id: uuid.UUID
    profile_b_id: uuid.UUID
    created_at: datetime


class IntroductionCreate(APIModel):
    profile_a_id: uuid.UUID
    profile_b_id: uuid.UUID
    coordinator_notes: str | None = None


class IntroductionPublic(APIModel):
    id: uuid.UUID
    coordinator_id: uuid.UUID
    profile_a_id: uuid.UUID
    profile_b_id: uuid.UUID
    status: IntroductionStatus
    coordinator_notes: str | None
    created_at: datetime
    updated_at: datetime


class ProfileNoteCreate(APIModel):
    note: str = Field(min_length=1, max_length=5000)


class ProfileNotePublic(APIModel):
    id: uuid.UUID
    profile_id: uuid.UUID
    author_id: uuid.UUID
    note: str
    created_at: datetime