from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ForbiddenError, NotFoundError, ValidationAppError
from app.db.models.education import EducationCredential
from app.db.models.enums import ProfileStatus, UserRole, VerificationStatus
from app.db.models.profile import MatrimonyProfile
from app.db.models.user import User
from app.schemas.education import EducationCreate, EducationPublic, EducationReview
from app.services.storage import save_upload


async def add_education(
    db: AsyncSession, user: User, data: EducationCreate, document: bytes | None, filename: str | None
) -> EducationPublic:
    result = await db.execute(select(MatrimonyProfile).where(MatrimonyProfile.user_id == user.id))
    profile = result.scalar_one_or_none()
    if profile is None:
        raise NotFoundError("Profile not found", code="profile_not_found")

    doc_path = None
    if document and filename:
        doc_path = await save_upload(document, filename, subdir="degrees")

    cred = EducationCredential(profile_id=profile.id, document_path=doc_path, **data.model_dump())
    db.add(cred)
    await db.commit()
    await db.refresh(cred)
    return EducationPublic.model_validate(cred)


async def list_my_education(db: AsyncSession, user: User) -> list[EducationPublic]:
    result = await db.execute(select(MatrimonyProfile).where(MatrimonyProfile.user_id == user.id))
    profile = result.scalar_one_or_none()
    if profile is None:
        raise NotFoundError("Profile not found", code="profile_not_found")

    creds = await db.execute(
        select(EducationCredential)
        .where(EducationCredential.profile_id == profile.id)
        .order_by(EducationCredential.created_at.desc())
    )
    return [EducationPublic.model_validate(c) for c in creds.scalars().all()]


async def list_pending_education(db: AsyncSession, limit: int = 50, offset: int = 0) -> list[EducationPublic]:
    result = await db.execute(
        select(EducationCredential)
        .where(EducationCredential.verification_status == VerificationStatus.PENDING)
        .order_by(EducationCredential.created_at)
        .limit(limit)
        .offset(offset)
    )
    return [EducationPublic.model_validate(c) for c in result.scalars().all()]


async def review_education(
    db: AsyncSession, reviewer: User, credential_id: UUID, data: EducationReview
) -> EducationPublic:
    if reviewer.role not in {UserRole.COORDINATOR, UserRole.ADMIN}:
        raise ForbiddenError("Not allowed", code="forbidden")
    if data.verification_status == VerificationStatus.PENDING:
        raise ValidationAppError("Use approved or rejected", code="invalid_status")

    cred = await db.get(EducationCredential, credential_id)
    if cred is None:
        raise NotFoundError("Credential not found", code="credential_not_found")

    cred.verification_status = data.verification_status
    cred.reviewer_notes = data.reviewer_notes
    cred.reviewed_by_id = reviewer.id
    cred.reviewed_at = datetime.now(UTC)

    profile = await db.get(MatrimonyProfile, cred.profile_id)
    if profile and data.verification_status == VerificationStatus.APPROVED:
        if profile.status == ProfileStatus.PENDING_VERIFICATION:
            profile.status = ProfileStatus.ACTIVE

    await db.commit()
    await db.refresh(cred)
    return EducationPublic.model_validate(cred)