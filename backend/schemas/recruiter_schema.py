"""
Pydantic schemas for the AI-Powered Resume Screening & Job Matching Platform.
"""

from typing import Optional
from pydantic import BaseModel, Field


class CandidateProfile(BaseModel):
    id: int
    filename: str
    candidate_name: str
    email: str = ""
    phone: str = ""
    linkedin: str = ""
    github: str = ""
    summary: str = ""
    skills: list[str] = Field(default_factory=list)
    qualifications: list[str] = Field(default_factory=list)
    experience: list[str] = Field(default_factory=list)
    experience_years: float = 0.0
    certifications: list[str] = Field(default_factory=list)
    uploaded_at: str
    # Optional fields populated when filtering within a job context
    latest_score: Optional[float] = None
    latest_status: Optional[str] = None
    latest_job_title: Optional[str] = None


class JobCreateRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=200)
    department: str = ""
    location: str = ""
    employment_type: str = "Full-time"
    description: str = Field(..., min_length=10)
    required_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)
    required_qualifications: str = ""
    min_experience_years: float = Field(default=0.0, ge=0.0, le=50.0)
    preferred_certifications: list[str] = Field(default_factory=list)
    cutoff_score: float = Field(default=65.0, ge=0.0, le=100.0)


class JobDescriptionRecord(BaseModel):
    id: int
    title: str
    department: str = ""
    location: str = ""
    employment_type: str = "Full-time"
    description: str
    required_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)
    required_qualifications: str = ""
    min_experience_years: float = 0.0
    preferred_certifications: list[str] = Field(default_factory=list)
    cutoff_score: float = 65.0
    source_type: str = "created"
    source_filename: str = ""
    created_at: str


class ScreenJobRequest(BaseModel):
    candidate_ids: Optional[list[int]] = None
    cutoff_score: Optional[float] = Field(default=None, ge=0.0, le=100.0)


class ApplicationMatchResult(BaseModel):
    id: int
    run_id: Optional[int] = None
    job_id: int
    candidate_id: int
    job_title: str
    candidate_name: str
    candidate_filename: str
    suitability_score: float
    skill_score: float
    semantic_score: float
    experience_score: float
    qualification_score: float
    certification_score: float
    rank: int
    status: str
    matched_skills: list[str] = Field(default_factory=list)
    missing_skills: list[str] = Field(default_factory=list)
    bonus_skills: list[str] = Field(default_factory=list)
    recommendation: str
    ai_review: str = ""
    manual_override: bool = False
    applied_at: str
    candidate_skills: list[str] = Field(default_factory=list)
    candidate_qualifications: list[str] = Field(default_factory=list)
    candidate_experience: list[str] = Field(default_factory=list)
    candidate_experience_years: float = 0.0
    candidate_certifications: list[str] = Field(default_factory=list)
    candidate_email: str = ""


class ScreeningRunSummary(BaseModel):
    id: int
    job_id: int
    job_title: str
    cutoff_score: float
    total_candidates: int
    shortlisted_count: int
    rejected_count: int
    average_score: float
    top_score: float
    created_at: str


class StatusUpdateRequest(BaseModel):
    status: str = Field(..., pattern="^(Shortlisted|Rejected)$")
