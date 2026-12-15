from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class JobCreate(BaseModel):
    title: str = Field(min_length=2, max_length=255)
    description: str = Field(min_length=10, max_length=20000)
    company: str = Field(min_length=2, max_length=255)
    location: str | None = Field(default=None, max_length=255)
    experience_required: str | None = Field(default=None, max_length=255)
    required_skills: str | None = Field(default=None, max_length=5000)
    status: str = Field(default="open", pattern="^(open|closed)$")
    visibility: str = Field(default="public", pattern="^(public|college_exclusive)$")


class JobUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=255)
    description: str | None = Field(default=None, min_length=10, max_length=20000)
    company: str | None = Field(default=None, min_length=2, max_length=255)
    location: str | None = Field(default=None, max_length=255)
    experience_required: str | None = Field(default=None, max_length=255)
    required_skills: str | None = Field(default=None, max_length=5000)
    status: str | None = Field(default=None, pattern="^(open|closed)$")
    visibility: str | None = Field(default=None, pattern="^(public|college_exclusive)$")


class JobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    company: str
    location: str | None = None
    experience_required: str | None = None
    required_skills: str | None = None
    created_by: int | None = None
    organization_id: int | None = None
    status: str = "open"
    visibility: str = "public"
    created_at: datetime | None = None


class JobMatchResponse(BaseModel):
    match_score: float
    matched_skills: list[str]
    missing_skills: list[str]


class CareerAnalysisResponse(BaseModel):
    match_score: float
    matched_skills: list[str]
    missing_skills: list[str]
    skill_gap_count: int
    recommendations: list[dict]


class CareerAdviceResponse(BaseModel):
    advice: str


class CareerAssistantRequest(BaseModel):
    question: str = Field(min_length=2, max_length=2000)


class CareerAssistantResponse(BaseModel):
    answer: str
