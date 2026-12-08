import uuid
from datetime import date, datetime

from sqlalchemy import Date, DateTime, Enum, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.models.enums import Gender, ProfileStatus


class MatrimonyProfile(Base):
    __tablename__ = "matrimony_profiles"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), unique=True, index=True
    )
    display_name: Mapped[str] = mapped_column(String(120))
    gender: Mapped[Gender] = mapped_column(Enum(Gender, name="gender"))
    date_of_birth: Mapped[date] = mapped_column(Date)
    city: Mapped[str] = mapped_column(String(120))
    state: Mapped[str] = mapped_column(String(120))
    country: Mapped[str] = mapped_column(String(120), default="India")
    profession: Mapped[str | None] = mapped_column(String(200), nullable=True)
    employer: Mapped[str | None] = mapped_column(String(200), nullable=True)
    annual_income_band: Mapped[str | None] = mapped_column(String(80), nullable=True)
    about: Mapped[str | None] = mapped_column(Text, nullable=True)
    partner_expectations: Mapped[str | None] = mapped_column(Text, nullable=True)
    religion: Mapped[str | None] = mapped_column(String(80), nullable=True)
    community: Mapped[str | None] = mapped_column(String(80), nullable=True)
    mother_tongue: Mapped[str | None] = mapped_column(String(80), nullable=True)
    height_cm: Mapped[int | None] = mapped_column(Integer, nullable=True)
    photo_path: Mapped[str | None] = mapped_column(String(512), nullable=True)
    visibility: Mapped[str] = mapped_column(String(40), default="curator_only")
    status: Mapped[ProfileStatus] = mapped_column(
        Enum(ProfileStatus, name="profile_status"), default=ProfileStatus.DRAFT
    )
    referred_by_coordinator_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    user: Mapped["User"] = relationship(back_populates="profile", foreign_keys=[user_id])
    education_credentials: Mapped[list["EducationCredential"]] = relationship(
        back_populates="profile", cascade="all, delete-orphan"
    )
    family_links: Mapped[list["FamilyLink"]] = relationship(
        back_populates="member_profile", cascade="all, delete-orphan"
    )


class FamilyLink(Base):
    __tablename__ = "family_links"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    member_profile_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("matrimony_profiles.id", ondelete="CASCADE"), index=True
    )
    family_user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    relation: Mapped[str] = mapped_column(String(80))
    can_view_photos: Mapped[bool] = mapped_column(default=False)
    can_view_contact: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    member_profile: Mapped["MatrimonyProfile"] = relationship(back_populates="family_links")
    family_user: Mapped["User"] = relationship(
        back_populates="family_links_as_family",
        foreign_keys=[family_user_id],
    )