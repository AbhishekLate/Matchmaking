import uuid
from datetime import date, datetime

from pydantic import Field

from app.db.models.enums import Gender, ProfileStatus
from app.schemas.common import APIModel


class ProfileCreate(APIModel):
    display_name: str = Field(min_length=2, max_length=120)
    gender: Gender
    date_of_birth: date
    city: str = Field(max_length=120)
    state: str = Field(max_length=120)
    country: str = Field(default="India", max_length=120)
    profession: str | None = Field(default=None, max_length=200)
    employer: str | None = None
    annual_income_band: str | None = None
    about: str | None = None
    partner_expectations: str | None = None
    religion: str | None = None
    community: str | None = None
    mother_tongue: str | None = None
    height_cm: int | None = Field(default=None, ge=100, le=250)
    visibility: str = Field(default="curator_only", max_length=40)


class ProfileUpdate(APIModel):
    display_name: str | None = Field(default=None, min_length=2, max_length=120)
    city: str | None = None
    state: str | None = None
    country: str | None = None
    profession: str | None = None
    employer: str | None = None
    annual_income_band: str | None = None
    about: str | None = None
    partner_expectations: str | None = None
    religion: str | None = None
    community: str | None = None
    mother_tongue: str | None = None
    height_cm: int | None = Field(default=None, ge=100, le=250)
    visibility: str | None = None


class ProfilePublic(APIModel):
    id: uuid.UUID
    user_id: uuid.UUID
    display_name: str
    gender: Gender
    date_of_birth: date
    city: str
    state: str
    country: str
    profession: str | None
    employer: str | None
    annual_income_band: str | None
    about: str | None
    partner_expectations: str | None
    religion: str | None
    community: str | None
    mother_tongue: str | None
    height_cm: int | None
    visibility: str
    status: ProfileStatus
    has_verified_degree: bool = False
    created_at: datetime
    updated_at: datetime


class ProfileSubmitVerification(APIModel):
    pass


class FamilyLinkCreate(APIModel):
    family_phone: str
    relation: str = Field(max_length=80)
    can_view_photos: bool = False
    can_view_contact: bool = False


class FamilyLinkPublic(APIModel):
    id: uuid.UUID
    member_profile_id: uuid.UUID
    family_user_id: uuid.UUID
    relation: str
    can_view_photos: bool
    can_view_contact: bool