from uuid import UUID

from fastapi import APIRouter, File, Form, UploadFile

from app.core.deps import CoordinatorUser, CurrentUser, DbSession
from app.db.models.enums import DegreeLevel
from app.schemas.education import EducationCreate, EducationPublic, EducationReview
from app.services import education as education_service

router = APIRouter(prefix="/education", tags=["education"])


@router.get("/me", response_model=list[EducationPublic])
async def list_my_education(user: CurrentUser, db: DbSession) -> list[EducationPublic]:
    return await education_service.list_my_education(db, user)


@router.post("/me", response_model=EducationPublic, status_code=201)
async def add_my_education(
    user: CurrentUser,
    db: DbSession,
    degree_level: DegreeLevel = Form(...),
    field_of_study: str = Form(...),
    institution: str = Form(...),
    graduation_year: int | None = Form(None),
    document: UploadFile | None = File(None),
) -> EducationPublic:
    data = EducationCreate(
        degree_level=degree_level,
        field_of_study=field_of_study,
        institution=institution,
        graduation_year=graduation_year,
    )
    file_bytes = None
    filename = None
    if document and document.filename:
        file_bytes = await document.read()
        filename = document.filename
    return await education_service.add_education(db, user, data, file_bytes, filename)


@router.get("/pending", response_model=list[EducationPublic])
async def pending_education(_: CoordinatorUser, db: DbSession) -> list[EducationPublic]:
    return await education_service.list_pending_education(db)


@router.post("/{credential_id}/review", response_model=EducationPublic)
async def review_credential(
    credential_id: UUID,
    body: EducationReview,
    reviewer: CoordinatorUser,
    db: DbSession,
) -> EducationPublic:
    return await education_service.review_education(db, reviewer, credential_id, body)