from uuid import UUID

from fastapi import APIRouter, Query

from app.core.deps import CoordinatorUser, CurrentUser, DbSession
from app.db.models.enums import ProfileStatus
from app.schemas.common import PaginatedResponse
from app.schemas.profile import (
    FamilyLinkCreate,
    FamilyLinkPublic,
    ProfileCreate,
    ProfilePublic,
    ProfileUpdate,
)
from app.services import profile as profile_service

router = APIRouter(prefix="/profiles", tags=["profiles"])


@router.get("/me", response_model=ProfilePublic)
async def get_my_profile(user: CurrentUser, db: DbSession) -> ProfilePublic:
    return await profile_service.get_profile_for_user(db, user)


@router.post("", response_model=ProfilePublic, status_code=201)
async def create_my_profile(user: CurrentUser, db: DbSession, body: ProfileCreate) -> ProfilePublic:
    return await profile_service.create_profile(db, user, body)


@router.patch("/me", response_model=ProfilePublic)
async def update_my_profile(user: CurrentUser, db: DbSession, body: ProfileUpdate) -> ProfilePublic:
    return await profile_service.update_profile(db, user, body)


@router.post("/me/submit-verification", response_model=ProfilePublic)
async def submit_verification(user: CurrentUser, db: DbSession) -> ProfilePublic:
    return await profile_service.submit_for_verification(db, user)


@router.get("/browse", response_model=PaginatedResponse[ProfilePublic])
async def browse_profiles(
    user: CurrentUser,
    db: DbSession,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    city: str | None = None,
) -> PaginatedResponse[ProfilePublic]:
    items, total = await profile_service.list_browse_profiles(db, user, limit=limit, offset=offset, city=city)
    return PaginatedResponse(items=items, total=total, limit=limit, offset=offset)


@router.patch("/{profile_id}/status", response_model=ProfilePublic)
async def set_profile_status(
    profile_id: UUID,
    status: ProfileStatus,
    _: CoordinatorUser,
    db: DbSession,
) -> ProfilePublic:
    return await profile_service.coordinator_set_profile_status(db, profile_id, status)


@router.post("/me/family-links", response_model=FamilyLinkPublic, status_code=201)
async def add_family_link(user: CurrentUser, db: DbSession, body: FamilyLinkCreate) -> FamilyLinkPublic:
    link = await profile_service.link_family_member(db, user, body)
    return FamilyLinkPublic.model_validate(link)