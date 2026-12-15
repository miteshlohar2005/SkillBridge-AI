"""Organization schemas for API request/response validation.

Defines Pydantic models for organization CRUD operations, memberships,
and Phase 2 portal summaries.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class OrganizationCreate(BaseModel):
    """Schema for creating a new organization."""

    name: str = Field(min_length=2, max_length=255)
    type: str = Field(min_length=1, max_length=50)  # 'company' | 'college'
    domain: str | None = Field(default=None, max_length=255)
    is_verified: bool = Field(default=False)


class OrganizationUpdate(BaseModel):
    """Schema for updating an organization."""

    name: str | None = Field(default=None, min_length=2, max_length=255)
    domain: str | None = Field(default=None, max_length=255)
    is_verified: bool | None = Field(default=None)


class OrganizationResponse(BaseModel):
    """Schema for organization response."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    type: str
    domain: str | None = None
    is_verified: bool = False
    member_count: int = 0
    created_at: datetime | None = None
    updated_at: datetime | None = None


class MembershipCreate(BaseModel):
    """Schema for creating a membership."""

    user_id: int
    role: str = Field(default="student")


class MembershipUpdate(BaseModel):
    """Schema for updating a membership role."""

    role: str = Field(default="student")


class MembershipResponse(BaseModel):
    """Schema for membership response."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    organization_id: int
    user_id: int
    role: str
    joined_at: datetime | None = None
    is_active: bool = True


class OrganizationMemberResponse(BaseModel):
    """Schema for organization member summary."""

    model_config = ConfigDict(from_attributes=True)

    user_id: int
    role: str
    joined_at: datetime | None = None


class AdminStatisticsResponse(BaseModel):
    total_organizations: int
    total_companies: int
    total_colleges: int
    verified_organizations: int
    pending_approvals: int
    total_users: int
    total_students: int
    total_company_users: int
    total_college_users: int
    total_admins: int
    total_jobs: int
    total_resumes: int


class CollegeCohortCreate(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    department: str | None = Field(default=None, max_length=255)
    graduation_year: int | None = Field(default=None, ge=1950, le=2100)


class CollegeCohortResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    organization_id: int
    name: str
    department: str | None = None
    graduation_year: int | None = None
    student_count: int = 0
    is_active: bool = True
    created_at: datetime | None = None


class CollegeDepartmentCreate(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    code: str | None = Field(default=None, max_length=100)
    description: str | None = Field(default=None, max_length=2000)


class CollegeDepartmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    organization_id: int
    name: str
    code: str | None = None
    description: str | None = None
    student_count: int = 0
    created_at: datetime | None = None


class CollegeStudentSummary(BaseModel):
    id: int
    full_name: str
    email: str
    approval_status: str
    cohort_id: int | None = None
    skills: list[str] = []


class CollegeProfileResponse(BaseModel):
    has_organization: bool
    organization_id: int | None = None
    college_name: str | None = None
    domain: str | None = None
    is_verified: bool = False
    department_count: int = 0
    cohort_count: int = 0
    student_count: int = 0


class CompanyProfileResponse(BaseModel):
    has_organization: bool
    organization_id: int | None = None
    company_name: str | None = None
    domain: str | None = None
    is_verified: bool = False
    job_count: int = 0
    open_job_count: int = 0
