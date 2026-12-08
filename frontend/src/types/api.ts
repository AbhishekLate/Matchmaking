export type UserRole = "member" | "family" | "coordinator" | "admin";
export type ProfileStatus = "draft" | "pending_verification" | "active" | "suspended";
export type Gender = "male" | "female" | "other";
export type DegreeLevel = "diploma" | "bachelors" | "masters" | "doctorate" | "professional";
export type VerificationStatus = "pending" | "approved" | "rejected";
export type InterestStatus = "pending" | "accepted" | "declined" | "withdrawn";

export interface TokenPair {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface UserPublic {
  id: string;
  phone: string;
  email: string | null;
  role: UserRole;
  is_phone_verified: boolean;
  created_at: string;
}

export interface ProfilePublic {
  id: string;
  user_id: string;
  display_name: string;
  gender: Gender;
  date_of_birth: string;
  city: string;
  state: string;
  country: string;
  profession: string | null;
  employer: string | null;
  annual_income_band: string | null;
  about: string | null;
  partner_expectations: string | null;
  religion: string | null;
  community: string | null;
  mother_tongue: string | null;
  height_cm: number | null;
  visibility: string;
  status: ProfileStatus;
  has_verified_degree: boolean;
  created_at: string;
  updated_at: string;
}

export interface EducationPublic {
  id: string;
  profile_id: string;
  degree_level: DegreeLevel;
  field_of_study: string;
  institution: string;
  graduation_year: number | null;
  document_path: string | null;
  verification_status: VerificationStatus;
  reviewer_notes: string | null;
  reviewed_at: string | null;
  created_at: string;
}

export interface PaginatedProfiles {
  items: ProfilePublic[];
  total: number;
  limit: number;
  offset: number;
}

export interface InterestPublic {
  id: string;
  from_profile_id: string;
  to_profile_id: string;
  status: InterestStatus;
  message: string | null;
  created_at: string;
  updated_at: string;
}

export interface MutualMatchPublic {
  id: string;
  profile_a_id: string;
  profile_b_id: string;
  created_at: string;
}

export interface IntroductionPublic {
  id: string;
  coordinator_id: string;
  profile_a_id: string;
  profile_b_id: string;
  status: string;
  coordinator_notes: string | null;
  created_at: string;
  updated_at: string;
}

export interface ApiError {
  code?: string;
  message?: string;
}