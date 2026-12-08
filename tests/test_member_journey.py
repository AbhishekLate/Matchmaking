import uuid

import pytest

from app.db.models.enums import DegreeLevel, VerificationStatus


@pytest.mark.asyncio
async def test_member_and_coordinator_journey(client, unique_phone):
    member_phone = unique_phone
    coord_phone = f"+91{uuid.uuid4().int % 10**10:010d}"

    otp_resp = await client.post("/api/v1/auth/otp/request", json={"phone": member_phone})
    assert otp_resp.status_code == 200
    dev_otp = otp_resp.json()["dev_otp"]
    token_resp = await client.post(
        "/api/v1/auth/otp/verify",
        json={"phone": member_phone, "otp": dev_otp},
    )
    assert token_resp.status_code == 200
    member_headers = {"Authorization": f"Bearer {token_resp.json()['access_token']}"}

    profile_body = {
        "display_name": "Asha Sharma",
        "gender": "female",
        "date_of_birth": "1996-05-12",
        "city": "Pune",
        "state": "Maharashtra",
        "profession": "Software Engineer",
    }
    created = await client.post("/api/v1/profiles", json=profile_body, headers=member_headers)
    assert created.status_code == 201

    files = {"document": ("degree.pdf", b"%PDF-1.4 test", "application/pdf")}
    edu = await client.post(
        "/api/v1/education/me",
        data={
            "degree_level": DegreeLevel.BACHELORS.value,
            "field_of_study": "Computer Science",
            "institution": "Pune University",
            "graduation_year": "2018",
        },
        files=files,
        headers=member_headers,
    )
    assert edu.status_code == 201
    credential_id = edu.json()["id"]

    submit = await client.post("/api/v1/profiles/me/submit-verification", headers=member_headers)
    assert submit.status_code == 200
    assert submit.json()["status"] == "pending_verification"

    coord_otp = await client.post("/api/v1/auth/otp/request", json={"phone": coord_phone})
    coord_verify = await client.post(
        "/api/v1/auth/otp/verify",
        json={"phone": coord_phone, "otp": coord_otp.json()["dev_otp"]},
    )
    assert coord_verify.status_code == 200

    from sqlalchemy import select

    from app.db.models.enums import UserRole
    from app.db.models.user import User
    from app.db.session import AsyncSessionLocal

    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User).where(User.phone == coord_phone))
        user = result.scalar_one()
        user.role = UserRole.COORDINATOR
        await session.commit()

    coord_token = (
        await client.post(
            "/api/v1/auth/otp/verify",
            json={"phone": coord_phone, "otp": (await client.post("/api/v1/auth/otp/request", json={"phone": coord_phone})).json()["dev_otp"]},
        )
    ).json()["access_token"]
    coord_headers = {"Authorization": f"Bearer {coord_token}"}

    review = await client.post(
        f"/api/v1/education/{credential_id}/review",
        json={"verification_status": VerificationStatus.APPROVED.value},
        headers=coord_headers,
    )
    assert review.status_code == 200
    assert review.json()["verification_status"] == "approved"

    me = await client.get("/api/v1/profiles/me", headers=member_headers)
    assert me.json()["status"] == "active"
    assert me.json()["has_verified_degree"] is True