import uuid
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.models.enums import DegreeLevel, VerificationStatus


class EducationCredential(Base):
    __tablename__ = "education_credentials"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    profile_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("matrimony_profiles.id", ondelete="CASCADE"), index=True
    )
    degree_level: Mapped[DegreeLevel] = mapped_column(Enum(DegreeLevel, name="degree_level"))
    field_of_study: Mapped[str] = mapped_column(String(200))
    institution: Mapped[str] = mapped_column(String(300))
    graduation_year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    document_path: Mapped[str | None] = mapped_column(String(512), nullable=True)
    verification_status: Mapped[VerificationStatus] = mapped_column(
        Enum(VerificationStatus, name="verification_status"), default=VerificationStatus.PENDING
    )
    reviewer_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    reviewed_by_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    profile: Mapped["MatrimonyProfile"] = relationship(back_populates="education_credentials")