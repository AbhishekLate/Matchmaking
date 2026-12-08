from uuid import UUID

from fastapi import APIRouter

from app.core.deps import CoordinatorUser, CurrentUser, DbSession
from app.schemas.matching import (
    InterestCreate,
    InterestPublic,
    InterestRespond,
    IntroductionCreate,
    IntroductionPublic,
    MutualMatchPublic,
    ProfileNoteCreate,
    ProfileNotePublic,
)
from app.services import matching as matching_service

router = APIRouter(prefix="/matching", tags=["matching"])


@router.post("/interests", response_model=InterestPublic, status_code=201)
async def send_interest(user: CurrentUser, db: DbSession, body: InterestCreate) -> InterestPublic:
    return await matching_service.express_interest(db, user, body)


@router.get("/interests", response_model=list[InterestPublic])
async def list_interests(user: CurrentUser, db: DbSession) -> list[InterestPublic]:
    return await matching_service.list_my_interests(db, user)


@router.post("/interests/{interest_id}/respond", response_model=InterestPublic)
async def respond_interest(
    interest_id: UUID,
    body: InterestRespond,
    user: CurrentUser,
    db: DbSession,
) -> InterestPublic:
    return await matching_service.respond_to_interest(db, user, interest_id, body.accept)


@router.get("/matches", response_model=list[MutualMatchPublic])
async def list_matches(user: CurrentUser, db: DbSession) -> list[MutualMatchPublic]:
    return await matching_service.list_mutual_matches(db, user)


@router.post("/introductions", response_model=IntroductionPublic, status_code=201)
async def create_introduction(
    coordinator: CoordinatorUser,
    db: DbSession,
    body: IntroductionCreate,
) -> IntroductionPublic:
    return await matching_service.create_introduction(db, coordinator, body)


@router.get("/introductions", response_model=list[IntroductionPublic])
async def list_introductions(coordinator: CoordinatorUser, db: DbSession) -> list[IntroductionPublic]:
    return await matching_service.list_introductions(db, coordinator)


@router.post("/profiles/{profile_id}/notes", response_model=ProfileNotePublic, status_code=201)
async def add_note(
    profile_id: UUID,
    body: ProfileNoteCreate,
    coordinator: CoordinatorUser,
    db: DbSession,
) -> ProfileNotePublic:
    return await matching_service.add_profile_note(db, coordinator, profile_id, body)