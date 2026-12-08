import uuid
from datetime import datetime

from pydantic import Field

from app.db.models.enums import DegreeLevel, VerificationStatus
from app.schemas.common import APIModel


class EducationCreate(APIModel):
    degree_level: DegreeLevel
    field_of_study: str = Field(max_length=200)
    institution: str = Field(max_length=300)
    graduation_year: int | None = Field(default=None, ge=1950, le=2100)


class EducationPublic(APIModel):
    id: uuid.UUID
    profile_id: uuid.UUID
    degree_level: DegreeLevel
    field_of_study: str
    institution: str
    graduation_year: int | None
    document_path: str | None
    verification_status: VerificationStatus
    reviewer_notes: str | None
    reviewed_at: datetime | None
    created_at: datetime


class EducationReview(APIModel):
    verification_status: VerificationStatus
    reviewer_notes: str | None = None