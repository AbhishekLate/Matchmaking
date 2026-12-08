from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, ForbiddenError, NotFoundError, ValidationAppError
from app.db.models.enums import InterestStatus, IntroductionStatus, ProfileStatus, UserRole
from app.db.models.matching import CoordinatorIntroduction, Interest, MutualMatch, ProfileNote
from app.db.models.profile import MatrimonyProfile
from app.db.models.user import User
from app.schemas.matching import (
    InterestCreate,
    InterestPublic,
    IntroductionCreate,
    IntroductionPublic,
    MutualMatchPublic,
    ProfileNoteCreate,
    ProfileNotePublic,
)


async def _require_active_profile(db: AsyncSession, user_id: UUID) -> MatrimonyProfile:
    result = await db.execute(select(MatrimonyProfile).where(MatrimonyProfile.user_id == user_id))
    profile = result.scalar_one_or_none()
    if profile is None:
        raise NotFoundError("Profile not found", code="profile_not_found")
    if profile.status != ProfileStatus.ACTIVE:
        raise ForbiddenError("Profile must be active", code="not_active")
    return profile


async def express_interest(db: AsyncSession, user: User, data: InterestCreate) -> InterestPublic:
    from_profile = await _require_active_profile(db, user.id)
    if data.to_profile_id == from_profile.id:
        raise ValidationAppError("Cannot express interest in yourself", code="self_interest")

    to_profile = await db.get(MatrimonyProfile, data.to_profile_id)
    if to_profile is None or to_profile.status != ProfileStatus.ACTIVE:
        raise NotFoundError("Target profile not available", code="target_not_found")

    existing = await db.execute(
        select(Interest).where(
            Interest.from_profile_id == from_profile.id,
            Interest.to_profile_id == data.to_profile_id,
        )
    )
    if existing.scalar_one_or_none():
        raise ConflictError("Interest already sent", code="interest_exists")

    interest = Interest(
        from_profile_id=from_profile.id,
        to_profile_id=data.to_profile_id,
        message=data.message,
        status=InterestStatus.PENDING,
    )
    db.add(interest)
    await db.commit()
    await db.refresh(interest)
    return InterestPublic.model_validate(interest)


async def respond_to_interest(
    db: AsyncSession, user: User, interest_id: UUID, accept: bool
) -> InterestPublic:
    to_profile = await _require_active_profile(db, user.id)
    interest = await db.get(Interest, interest_id)
    if interest is None or interest.to_profile_id != to_profile.id:
        raise NotFoundError("Interest not found", code="interest_not_found")
    if interest.status != InterestStatus.PENDING:
        raise ValidationAppError("Interest already resolved", code="already_resolved")

    interest.status = InterestStatus.ACCEPTED if accept else InterestStatus.DECLINED
    if accept:
        a, b = sorted([interest.from_profile_id, interest.to_profile_id], key=str)
        match_exists = await db.execute(
            select(MutualMatch).where(
                MutualMatch.profile_a_id == a,
                MutualMatch.profile_b_id == b,
            )
        )
        if match_exists.scalar_one_or_none() is None:
            db.add(MutualMatch(profile_a_id=a, profile_b_id=b))

    await db.commit()
    await db.refresh(interest)
    return InterestPublic.model_validate(interest)


async def list_my_interests(db: AsyncSession, user: User) -> list[InterestPublic]:
    profile = await _require_active_profile(db, user.id)
    sent = await db.execute(select(Interest).where(Interest.from_profile_id == profile.id))
    received = await db.execute(select(Interest).where(Interest.to_profile_id == profile.id))
    items = {i.id: i for i in sent.scalars().all()}
    for i in received.scalars().all():
        items[i.id] = i
    return [InterestPublic.model_validate(i) for i in items.values()]


async def list_mutual_matches(db: AsyncSession, user: User) -> list[MutualMatchPublic]:
    profile = await _require_active_profile(db, user.id)
    result = await db.execute(
        select(MutualMatch).where(
            or_(
                MutualMatch.profile_a_id == profile.id,
                MutualMatch.profile_b_id == profile.id,
            )
        )
    )
    return [MutualMatchPublic.model_validate(m) for m in result.scalars().all()]


async def create_introduction(
    db: AsyncSession, coordinator: User, data: IntroductionCreate
) -> IntroductionPublic:
    if coordinator.role not in {UserRole.COORDINATOR, UserRole.ADMIN}:
        raise ForbiddenError("Not allowed", code="forbidden")
    if data.profile_a_id == data.profile_b_id:
        raise ValidationAppError("Profiles must differ", code="invalid_pair")

    for pid in (data.profile_a_id, data.profile_b_id):
        p = await db.get(MatrimonyProfile, pid)
        if p is None or p.status != ProfileStatus.ACTIVE:
            raise NotFoundError("Profile not active", code="profile_not_active")

    intro = CoordinatorIntroduction(
        coordinator_id=coordinator.id,
        profile_a_id=data.profile_a_id,
        profile_b_id=data.profile_b_id,
        coordinator_notes=data.coordinator_notes,
        status=IntroductionStatus.PROPOSED,
    )
    db.add(intro)
    await db.commit()
    await db.refresh(intro)
    return IntroductionPublic.model_validate(intro)


async def list_introductions(db: AsyncSession, coordinator: User) -> list[IntroductionPublic]:
    if coordinator.role not in {UserRole.COORDINATOR, UserRole.ADMIN}:
        raise ForbiddenError("Not allowed", code="forbidden")
    q = select(CoordinatorIntroduction).order_by(CoordinatorIntroduction.created_at.desc())
    if coordinator.role == UserRole.COORDINATOR:
        q = q.where(CoordinatorIntroduction.coordinator_id == coordinator.id)
    result = await db.execute(q)
    return [IntroductionPublic.model_validate(i) for i in result.scalars().all()]


async def add_profile_note(
    db: AsyncSession, author: User, profile_id: UUID, data: ProfileNoteCreate
) -> ProfileNotePublic:
    if author.role not in {UserRole.COORDINATOR, UserRole.ADMIN}:
        raise ForbiddenError("Not allowed", code="forbidden")
    profile = await db.get(MatrimonyProfile, profile_id)
    if profile is None:
        raise NotFoundError("Profile not found", code="profile_not_found")

    note = ProfileNote(profile_id=profile_id, author_id=author.id, note=data.note)
    db.add(note)
    await db.commit()
    await db.refresh(note)
    return ProfileNotePublic.model_validate(note)