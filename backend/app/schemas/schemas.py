from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, ConfigDict


class AnalyzeRequest(BaseModel):
    """Used when resume/JD are pasted as plain text (no file upload)."""

    resume_text: str
    jd_text: str


class CategoryScore(BaseModel):
    score: float
    explanation: str


class MissingSkill(BaseModel):
    skill: str
    priority: str  # High | Medium | Low
    why: str


class RewrittenBullet(BaseModel):
    original: str
    improved: str
    why: str


class SuggestedProject(BaseModel):
    title: str
    skills_demonstrated: List[str]
    description: str
    tech_stack: List[str]
    difficulty: str
    estimated_time: str
    cv_bullet: str


class AnalysisResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    job_title: Optional[str] = None
    company: Optional[str] = None

    overall_score: float
    category_scores: Dict[str, CategoryScore]

    skills_present: List[str]
    skills_missing: List[MissingSkill]
    skills_partial: List[str]

    rewritten_bullets: List[RewrittenBullet]
    suggested_projects: List[SuggestedProject]

    explanation: Optional[str] = None
    ai_mode: str


class AnalysisListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    job_title: Optional[str] = None
    company: Optional[str] = None
    overall_score: float


class HealthResponse(BaseModel):
    status: str
    ai_mode: str
