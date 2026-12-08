from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.exceptions import ConflictError, ForbiddenError, NotFoundError, ValidationAppError
from app.db.models.education import EducationCredential
from app.db.models.enums import ProfileStatus, UserRole, VerificationStatus
from app.db.models.profile import FamilyLink, MatrimonyProfile
from app.db.models.user import User
from app.schemas.profile import FamilyLinkCreate, ProfileCreate, ProfilePublic, ProfileUpdate


def _profile_to_public(profile: MatrimonyProfile, *, has_verified_degree: bool) -> ProfilePublic:
    data = ProfilePublic.model_validate(profile)
    return data.model_copy(update={"has_verified_degree": has_verified_degree})


async def _verified_degree_flag(db: AsyncSession, profile_id: UUID) -> bool:
    result = await db.execute(
        select(func.count())
        .select_from(EducationCredential)
        .where(
            EducationCredential.profile_id == profile_id,
            EducationCredential.verification_status == VerificationStatus.APPROVED,
        )
    )
    return (result.scalar() or 0) > 0


async def get_profile_for_user(db: AsyncSession, user: User) -> ProfilePublic:
    result = await db.execute(
        select(MatrimonyProfile)
        .where(MatrimonyProfile.user_id == user.id)
        .options(selectinload(MatrimonyProfile.education_credentials))
    )
    profile = result.scalar_one_or_none()
    if profile is None:
        raise NotFoundError("Profile not found", code="profile_not_found")
    verified = await _verified_degree_flag(db, profile.id)
    return _profile_to_public(profile, has_verified_degree=verified)


async def create_profile(db: AsyncSession, user: User, data: ProfileCreate) -> ProfilePublic:
    if user.role not in {UserRole.MEMBER, UserRole.COORDINATOR, UserRole.ADMIN}:
        raise ForbiddenError("Only members can create matrimony profiles", code="forbidden")

    existing = await db.execute(select(MatrimonyProfile).where(MatrimonyProfile.user_id == user.id))
    if existing.scalar_one_or_none():
        raise ConflictError("Profile already exists", code="profile_exists")

    profile = MatrimonyProfile(user_id=user.id, **data.model_dump())
    db.add(profile)
    await db.commit()
    await db.refresh(profile)
    return _profile_to_public(profile, has_verified_degree=False)


async def update_profile(db: AsyncSession, user: User, data: ProfileUpdate) -> ProfilePublic:
    result = await db.execute(select(MatrimonyProfile).where(MatrimonyProfile.user_id == user.id))
    profile = result.scalar_one_or_none()
    if profile is None:
        raise NotFoundError("Profile not found", code="profile_not_found")
    if profile.status == ProfileStatus.SUSPENDED:
        raise ForbiddenError("Profile suspended", code="suspended")

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(profile, key, value)
    await db.commit()
    await db.refresh(profile)
    verified = await _verified_degree_flag(db, profile.id)
    return _profile_to_public(profile, has_verified_degree=verified)


async def submit_for_verification(db: AsyncSession, user: User) -> ProfilePublic:
    result = await db.execute(
        select(MatrimonyProfile)
        .where(MatrimonyProfile.user_id == user.id)
        .options(selectinload(MatrimonyProfile.education_credentials))
    )
    profile = result.scalar_one_or_none()
    if profile is None:
        raise NotFoundError("Profile not found", code="profile_not_found")

    if not profile.education_credentials:
        raise ValidationAppError(
            "Add at least one education credential before submission",
            code="education_required",
        )

    profile.status = ProfileStatus.PENDING_VERIFICATION
    await db.commit()
    await db.refresh(profile)
    verified = await _verified_degree_flag(db, profile.id)
    return _profile_to_public(profile, has_verified_degree=verified)


async def list_browse_profiles(
    db: AsyncSession,
    viewer: User,
    *,
    limit: int = 20,
    offset: int = 0,
    city: str | None = None,
) -> tuple[list[ProfilePublic], int]:
    if viewer.role == UserRole.MEMBER:
        own = await db.execute(select(MatrimonyProfile.id).where(MatrimonyProfile.user_id == viewer.id))
        own_id = own.scalar_one_or_none()
        if own_id is None:
            raise ValidationAppError("Complete your profile first", code="profile_required")
        own_profile = await db.get(MatrimonyProfile, own_id)
        if own_profile is None or own_profile.status != ProfileStatus.ACTIVE:
            raise ForbiddenError(
                "Your profile must be active and education-verified to browse",
                code="not_eligible",
            )
        verified = await _verified_degree_flag(db, own_id)
        if not verified:
            raise ForbiddenError("Education verification required to browse", code="not_verified")

    query = select(MatrimonyProfile).where(MatrimonyProfile.status == ProfileStatus.ACTIVE)
    if city:
        query = query.where(MatrimonyProfile.city.ilike(f"%{city}%"))
    if viewer.role == UserRole.MEMBER:
        own = await db.execute(select(MatrimonyProfile.id).where(MatrimonyProfile.user_id == viewer.id))
        own_id = own.scalar_one()
        query = query.where(MatrimonyProfile.id != own_id, MatrimonyProfile.visibility != "curator_only")

    count_q = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_q)).scalar() or 0
    result = await db.execute(query.order_by(MatrimonyProfile.created_at.desc()).limit(limit).offset(offset))
    profiles = result.scalars().all()

    public: list[ProfilePublic] = []
    for p in profiles:
        verified = await _verified_degree_flag(db, p.id)
        if verified:
            public.append(_profile_to_public(p, has_verified_degree=True))
    return public, total


async def coordinator_set_profile_status(
    db: AsyncSession, profile_id: UUID, status: ProfileStatus
) -> ProfilePublic:
    profile = await db.get(MatrimonyProfile, profile_id)
    if profile is None:
        raise NotFoundError("Profile not found", code="profile_not_found")
    profile.status = status
    await db.commit()
    await db.refresh(profile)
    verified = await _verified_degree_flag(db, profile.id)
    return _profile_to_public(profile, has_verified_degree=verified)


async def link_family_member(
    db: AsyncSession, member_user: User, data: FamilyLinkCreate
) -> FamilyLink:
    result = await db.execute(select(MatrimonyProfile).where(MatrimonyProfile.user_id == member_user.id))
    profile = result.scalar_one_or_none()
    if profile is None:
        raise NotFoundError("Profile not found", code="profile_not_found")

    family_result = await db.execute(select(User).where(User.phone == data.family_phone))
    family_user = family_result.scalar_one_or_none()
    if family_user is None:
        family_user = User(phone=data.family_phone, role=UserRole.FAMILY)
        db.add(family_user)
        await db.flush()
    elif family_user.role == UserRole.MEMBER:
        family_user.role = UserRole.FAMILY

    link = FamilyLink(
        member_profile_id=profile.id,
        family_user_id=family_user.id,
        relation=data.relation,
        can_view_photos=data.can_view_photos,
        can_view_contact=data.can_view_contact,
    )
    db.add(link)
    await db.commit()
    await db.refresh(link)
    return link