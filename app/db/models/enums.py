import enum


class UserRole(str, enum.Enum):
    MEMBER = "member"
    FAMILY = "family"
    COORDINATOR = "coordinator"
    ADMIN = "admin"


class ProfileStatus(str, enum.Enum):
    DRAFT = "draft"
    PENDING_VERIFICATION = "pending_verification"
    ACTIVE = "active"
    SUSPENDED = "suspended"


class Gender(str, enum.Enum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"


class DegreeLevel(str, enum.Enum):
    DIPLOMA = "diploma"
    BACHELORS = "bachelors"
    MASTERS = "masters"
    DOCTORATE = "doctorate"
    PROFESSIONAL = "professional"


class VerificationStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class InterestStatus(str, enum.Enum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    DECLINED = "declined"
    WITHDRAWN = "withdrawn"


class IntroductionStatus(str, enum.Enum):
    PROPOSED = "proposed"
    BOTH_ACCEPTED = "both_accepted"
    DECLINED = "declined"
    COMPLETED = "completed"